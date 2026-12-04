"""Manifest and localized skill assets, independent of the agent framework."""
from functools import lru_cache
from pathlib import Path
import re
from typing import Literal

from jinja2 import Environment, FileSystemLoader, nodes
from pydantic import BaseModel, ConfigDict, Field
import yaml

PROMPT_DIR = Path(__file__).resolve().parents[1] / 'assets/prompts'
Selection = Literal['all'] | list[str]


class UniqueKeysLoader(yaml.SafeLoader):
    """Fail on duplicate YAML keys instead of silently losing a skill definition."""


def _mapping(loader, node, deep=False):
    pairs = loader.construct_pairs(node, deep=deep)
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f'Duplicate YAML key: {key}')
        result[key] = value
    return result


UniqueKeysLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _mapping)


class Definition(BaseModel):
    model_config = ConfigDict(extra='forbid', frozen=True)


class Skill(Definition):
    prompt_dir: str
    tools: list[str]
    requires: list[str] = Field(default_factory=list)
    # One English file (<stem>_en.md) serves every language of the agent; the reply language comes from the
    # agent's global prompt.
    english_only: bool = False


class Binding(Definition):
    """An agent's own tools/requires for a skill, where they differ from the skill definition."""
    tools: list[str] | None = None
    requires: list[str] | None = None


class AgentConfig(Definition):
    prompt_dir: str
    # Global prompt file: {prompt_dir}/{prompt_stem}_{language}.md
    prompt_stem: str = 'agrinet'
    languages: list[str]
    enabled_skills: Selection = 'all'
    preloaded_skills: Selection = 'all'
    skill_variants: dict[str, str] = Field(default_factory=dict)
    # Subfolder of every skill folder holding this agent's own skill text (e.g. voice/), so channels keep separate
    # wording in the same skills tree. skill_variants still wins for a single skill.
    skill_variant: str | None = None
    # sections: global prompt + one "## Skill" section per active skill + catalog (chat).
    # slots: the global prompt places each skill's {% block %} parts with skill_part(skill, part) (voice-oan-api).
    layout: Literal['sections', 'slots'] = 'sections'
    skill_bindings: dict[str, Binding] = Field(default_factory=dict)


class EnvironmentConfig(Definition):
    allowed_skills: Selection = 'all'
    allowed_tools: Selection = 'all'


class Manifest(Definition):
    skills: dict[str, Skill]
    agents: dict[str, AgentConfig]
    environments: dict[str, EnvironmentConfig] = Field(default_factory=dict)


def select(value: Selection, available: set[str], label: str) -> set[str]:
    if value == 'all':
        return set(available)
    if len(value) != len(set(value)):
        raise ValueError(f'Duplicate {label}')
    unknown = set(value) - available
    if unknown:
        raise ValueError(f'Unknown or disallowed {label}: {sorted(unknown)}')
    return set(value)


class SkillCatalog:
    def __init__(self, root: Path = PROMPT_DIR):
        self.root = root.resolve()
        self.manifest = Manifest.model_validate(yaml.load(
            (self.root / 'manifest.yaml').read_text(), Loader=UniqueKeysLoader))
        self.env = Environment(loader=FileSystemLoader(self.root), autoescape=False)
        # Default for direct renders; render_prompt passes the session's enabled skills.
        self.env.globals['enabled_skills'] = set(self.manifest.skills)
        self.validate()

    @property
    def tools(self) -> set[str]:
        bound = [skill.tools for skill in self.manifest.skills.values()]
        bound += [b.tools for a in self.manifest.agents.values() for b in a.skill_bindings.values() if b.tools]
        return {name for tools in bound for name in tools}

    def skill_tools(self, name: str, agent: str = 'chat') -> list[str]:
        binding = self.manifest.agents[agent].skill_bindings.get(name) if agent in self.manifest.agents else None
        return binding.tools if binding and binding.tools is not None else self.manifest.skills[name].tools

    def skill_requires(self, name: str, agent: str = 'chat') -> list[str]:
        binding = self.manifest.agents[agent].skill_bindings.get(name) if agent in self.manifest.agents else None
        return binding.requires if binding and binding.requires is not None else self.manifest.skills[name].requires

    def resolve(self, skills: set[str], agent: str = 'chat') -> list[str]:
        """Expand dependencies in stable order, once each, before their consumers."""
        result, visiting, visited = [], [], set()

        def visit(name):
            if name not in self.manifest.skills:
                raise ValueError(f'Unknown required skill: {name}')
            if name in visiting:
                raise ValueError(f'Skill dependency cycle: {" -> ".join([*visiting, name])}')
            if name in visited:
                return
            visiting.append(name)
            for dependency in self.skill_requires(name, agent):
                visit(dependency)
            visiting.pop()
            visited.add(name)
            result.append(name)

        unknown = skills - set(self.manifest.skills)
        if unknown:
            raise ValueError(f'Unknown required skills: {sorted(unknown)}')
        for name in self.manifest.skills:
            if name in skills:
                visit(name)
        return result

    @lru_cache(maxsize=8)
    def agent_skills(self, agent: str = 'chat') -> frozenset[str]:
        """Skills that have text for this agent (a voice-only skill has no chat text, and the reverse)."""
        config = self.manifest.agents[agent]
        found = set()
        for name, skill in self.manifest.skills.items():
            folder = self.path(skill.prompt_dir)
            variant = config.skill_variants.get(name) or config.skill_variant
            if variant:
                folder = folder / variant
            language = 'en' if skill.english_only else config.languages[0]
            if (folder / f'{Path(skill.prompt_dir).name}_{language}.md').is_file():
                found.add(name)
        return frozenset(found)

    def tools_for(self, skills: set[str], agent: str = 'chat') -> set[str]:
        return {tool for name in self.resolve(skills, agent) for tool in self.skill_tools(name, agent)}

    def path(self, relative: str) -> Path:
        path = (self.root / relative).resolve()
        if not path.is_relative_to(self.root):
            raise ValueError(f'Prompt path outside assets: {relative}')
        return path

    # Front matter of each skill file: `summary` is required; the other keys are optional
    # and describe when to load the skill (see docs/session-state-and-history.md).
    DESCRIPTION_KEYS = {'summary', 'load_when', 'examples', 'not_for'}

    @lru_cache(maxsize=1024)
    def front_matter(self, skill_id: str, language: str, agent: str = 'chat') -> tuple[dict, str]:
        config = self.manifest.agents[agent]
        if language not in config.languages:
            raise ValueError(f'Unsupported language {language!r} for {agent}')
        skill = self.manifest.skills[skill_id]
        folder = self.path(skill.prompt_dir)
        stem = folder.name
        variant = config.skill_variants.get(skill_id) or config.skill_variant
        if variant:
            folder = self.path(str(folder.relative_to(self.root) / variant))
        text = (folder / f'{stem}_{"en" if skill.english_only else language}.md').read_text()
        match = re.match(r'\A---\n(.*?)\n---\n(.*)\Z', text, re.S)
        if not match:
            raise ValueError(f'Missing summary front matter: {folder}/{stem}_{language}.md')
        metadata = yaml.load(match[1], Loader=UniqueKeysLoader)
        if (not isinstance(metadata, dict) or 'summary' not in metadata or not set(metadata) <= self.DESCRIPTION_KEYS
                or not isinstance(metadata['summary'], str) or not metadata['summary'].strip() or not match[2].strip()):
            raise ValueError(f'Expected a nonempty summary and body: {skill_id}/{language}')
        if not all(isinstance(metadata.get(k, []), list) for k in ('load_when', 'examples', 'not_for')):
            raise ValueError(f'Invalid description fields: {skill_id}/{language}')
        return metadata, match[2]

    def document(self, skill_id: str, language: str, agent: str = 'chat') -> tuple[str, str]:
        metadata, body = self.front_matter(skill_id, language, agent)
        return metadata['summary'], body

    def render_summary(self, skill_id: str, language: str, context: dict, agent: str = 'chat') -> str:
        """One catalog line: summary, when to load, examples, what it is not for, and its tools.

        Always the English description: it is an instruction to the model, never shown to the farmer, and the
        structured English text (load when / examples / not for) is what makes on-demand loading reliable. The
        one-line translated summaries made the model ask instead of loading (combined eval 2026-11-23: load_skill
        calls English 44, Hindi 39, Marathi 30, Gujarati 29; soil health and PMFBY never loaded in Marathi).
        """
        if self.manifest.agents[agent].layout == 'slots':
            # voice-oan-api: the localized one-line summary of the agent's own skill file.
            metadata, _ = self.front_matter(skill_id, language, agent)
            return self.env.from_string(metadata['summary']).render(**context)
        metadata, _ = self.front_matter(skill_id, 'en', agent)
        render = lambda text: ' '.join(self.env.from_string(text).render(**context).split())
        parts = [render(metadata['summary'])]
        if metadata.get('load_when'):
            parts.append('Load when: ' + '; '.join(render(t) for t in metadata['load_when']) + '.')
        if metadata.get('examples'):
            parts.append('Examples: ' + ', '.join(f'"{render(t)}"' for t in metadata['examples']) + '.')
        if metadata.get('not_for'):
            parts.append('Not for: ' + '; '.join(render(t) for t in metadata['not_for']) + '.')
        tools = self.skill_tools(skill_id, agent)
        if tools:
            parts.append('Tools: ' + ', '.join(tools) + '.')
        return ' '.join(parts)

    def render_skill(self, skill_id: str, language: str, context: dict, agent: str = 'chat') -> str:
        return self.template(skill_id, language, agent).render(**context)

    @lru_cache(maxsize=1024)
    def template(self, skill_id: str, language: str, agent: str = 'chat'):
        _, body = self.document(skill_id, language, agent)
        return self.env.from_string(body)

    def render_part(self, skill_id: str, part: str, language: str, context: dict, agent: str = 'chat') -> str:
        """One {% block %} of a skill file, for a prompt that places skill parts itself (layout: slots)."""
        template = self.template(skill_id, language, agent)
        return ''.join(template.blocks[part](template.new_context(context)))

    def global_path(self, language: str, agent: str = 'chat') -> str:
        config = self.manifest.agents[agent]
        if language not in config.languages:
            raise ValueError(f'Unsupported language {language!r} for {agent}')
        return f'{config.prompt_dir}/{config.prompt_stem}_{language}.md'

    def render_global(self, language: str, context: dict, agent: str = 'chat',
                      active: set[str] | None = None) -> str:
        config = self.manifest.agents[agent]
        path = self.global_path(language, agent)
        if config.layout == 'sections':
            return self.env.get_template(path).render(**context)
        # slots (voice-oan-api): the global prompt pulls each active skill's parts into fixed positions.
        if active is None:
            enabled = select(config.enabled_skills, set(self.manifest.skills), 'agent skills')
            active = set(self.resolve(enabled, agent))
        context = {'enabled_skills': active, **context}

        def skill_part(skill_id, part):
            if skill_id not in active:
                return ''
            return self.render_part(skill_id, part, language, context, agent)
        result = self.env.get_template(path).render(**{**context, 'skill_part': skill_part})
        positioned = {skill for skill, _ in self.layout_parts(path)}
        # Skills without a slot in the global prompt are appended whole.
        for skill in self.manifest.skills:
            if skill not in positioned and skill in active:
                result += '\n\n' + self.render_skill(skill, language, context, agent)
        return result

    @lru_cache(maxsize=64)
    def layout_parts(self, path: str) -> tuple[tuple[str, str], ...]:
        parts = []
        for call in self.env.parse(self.path(path).read_text()).find_all(nodes.Call):
            if not isinstance(call.node, nodes.Name) or call.node.name != 'skill_part':
                continue
            if len(call.args) != 2 or not all(isinstance(arg, nodes.Const) for arg in call.args):
                raise ValueError(f'Expected literal skill ID and part: {path}')
            parts.append(tuple(arg.value for arg in call.args))
        return tuple(parts)

    def validate(self) -> None:
        m = self.manifest
        if not m.skills or not m.agents:
            raise ValueError('Manifest must define skills and agents')
        self._validate_skill_definitions()
        self.resolve(set(m.skills))  # Validate the entire catalogue, including unused skills.
        for agent, config in m.agents.items():
            self._validate_agent(agent, config)
        for name, config in m.environments.items():
            self._validate_environment(name, config)

    def _validate_skill_definitions(self) -> None:
        folders = []
        for name, skill in self.manifest.skills.items():
            if not re.fullmatch(r'[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)+', name):
                raise ValueError(f'Invalid skill ID: {name}')
            folder = self.path(skill.prompt_dir)
            if not folder.is_dir() or len(skill.tools) != len(set(skill.tools)):
                raise ValueError(f'Missing folder or duplicate tool binding: {name}')
            folders.append(folder)
            if len(skill.requires) != len(set(skill.requires)):
                raise ValueError(f'Duplicate required skill: {name}')
        if len(folders) != len(set(folders)):
            raise ValueError('Each skill needs its own prompt folder')

    def _validate_agent(self, agent: str, config: AgentConfig) -> None:
        roots = select(config.enabled_skills, set(self.manifest.skills), 'agent skills')
        unknown = set(config.skill_bindings) - set(self.manifest.skills)
        if unknown:
            raise ValueError(f'Binding for unknown skills: {agent}: {sorted(unknown)}')
        enabled = set(self.resolve(roots, agent))
        if config.preloaded_skills != 'all':
            # A preloaded skill must exist; it loads only where it is also enabled (e.g. off in bh-main).
            select(config.preloaded_skills, set(self.manifest.skills), 'preloaded skills')
        if not set(config.skill_variants) <= enabled:
            raise ValueError(f'Variant selected for unavailable skill: {agent}')
        if not config.languages or len(config.languages) != len(set(config.languages)):
            raise ValueError(f'Invalid languages: {agent}')
        for variant in [*config.skill_variants.values(), *([config.skill_variant] if config.skill_variant else [])]:
            if not re.fullmatch(r'[a-z][a-z0-9_]*', variant):
                raise ValueError(f'Invalid variant: {variant}')
        self._validate_language_assets(agent, config, enabled)

    def _validate_language_assets(self, agent: str, config: AgentConfig, enabled: set[str]) -> None:
        for language in config.languages:
            if not re.fullmatch('[a-z]{2,3}', language):
                raise ValueError(f'Invalid language: {language}')
            path = self.global_path(language, agent)
            if not self.path(path).is_file():
                raise ValueError(f'Missing global prompt: {agent}/{language}')
            for skill_id in enabled:
                self.document(skill_id, language, agent)
            if config.layout == 'slots':
                self._validate_parts(path, language, agent, enabled)

    def _validate_parts(self, path: str, language: str, agent: str, enabled: set[str]) -> None:
        """Every slot names an existing part, once; a placed skill has all its parts placed."""
        used = set()
        for skill, part in self.layout_parts(path):
            if skill not in self.manifest.skills:
                raise ValueError(f'Unknown skill in prompt slots: {skill}/{language}')
            if skill not in enabled:
                continue
            if (skill, part) in used or part not in self.template(skill, language, agent).blocks:
                raise ValueError(f'Duplicate or missing skill part: {skill}/{part}/{language}')
            used.add((skill, part))
        for skill in {name for name, _ in used}:
            for part in self.template(skill, language, agent).blocks:
                if (skill, part) not in used:
                    raise ValueError(f'Skill part omitted from prompt: {skill}/{part}/{language}')

    def _validate_environment(self, name: str, config: EnvironmentConfig) -> None:
        allowed = select(config.allowed_skills, set(self.manifest.skills), 'environment skills')
        tools = select(config.allowed_tools, self.tools, 'environment tools')
        if config.allowed_skills == 'all':
            return
        denied = set(self.resolve(allowed)) - allowed
        if denied:
            raise ValueError(f'{name} requires denied skills: {sorted(denied)}')
        for skill_id in allowed:
            missing = self.tools_for({skill_id}) - tools
            if missing:
                raise ValueError(f'{name}/{skill_id} requires denied tools: {sorted(missing)}')

    def validate_tools(self, tools: list) -> None:
        names = [tool.name for tool in tools]
        if len(names) != len(set(names)) or set(names) != self.tools:
            raise ValueError(f'Tool registry mismatch: unbound={sorted(set(names)-self.tools)}, '
                             f'unregistered={sorted(self.tools-set(names))}; duplicate registration is forbidden')


@lru_cache(maxsize=1)
def get_catalog() -> SkillCatalog:
    return SkillCatalog()
