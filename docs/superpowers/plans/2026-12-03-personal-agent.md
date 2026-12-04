# Personal Agent Implementation Plan (high level, minimal change)

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** An `assistant` profile on the voice surface: Bharati persona and advisory skills without call behaviour, plus an assistant-only mock transaction lookup.

> **Changed after execution (2026-12-04):** no `assistant_common.md` and no `reply_language`: bn, gu, pa, od are
> copies of the English prompt with the language name written in. The mock skill is one English file
> (other languages symlink to it), its scope was widened (OR/AP/PY/BK), and it is prompt only:
> no `mock_transaction_lookup` tool, the records are in the skill text. See `docs/skills.md`.

**Architecture:** Additive only. New manifest agent reusing voice's skill texts and slot layout, with its own prompt files. A request header picks the agent; the `voice_agent` object, voice prompts, voice skills, catalog code, streaming and output format are not changed.

**Tech Stack:** Python, FastAPI, pydantic-ai, Jinja2 prompt assets, pytest.

**Spec:** `docs/superpowers/specs/2026-12-03-personal-agent-design.md`

## Global Constraints

- Do not disturb the voice channel: no edits to `assets/prompts/voice/*`, any `skills/*/*/voice/*` existing file, `agents/skill_catalog.py`, `agents/skill_policy.py`, `agents/skills.py`. Voice render for every language byte-identical.
- Existing files touched (small, additive): `manifest.yaml` (new entries only), `agents/tools/__init__.py` (+1 tool), `app/voice/router.py`, `app/voice/completions.py`, `app/voice/service.py`, `agents/voice.py` (+1 context key).
- No request without `X-Call-Type` may behave differently from today.
- Assistant prompts: no call wording (call, caller, helpline, hold, feedback, goodbye ritual, end the call); never sets `end_interaction`.
- Own prompts: en, hi, ta, kn, mr, te, ml. `assistant_common.md` serves bn, gu, pa, od via symlinks `assistant_{bn,gu,pa,od}.md -> assistant_common.md` (no catalog change).
- `transaction.lookup` / `mock_transaction_lookup` enabled only for `assistant`.
- Commits: no Claude `Co-Authored-By` / attribution lines.

## Review Focus

- Request without `X-Call-Type` → identical prompt, tools and output to `bh-dev`.
- `X-Call-Type` with case/space (`Assistant `) → assistant; unknown (`foo`) → 400.
- ID spoken loosely ("or 10-24") → finds `OR1024`.
- Caller language bn → common prompt renders with "Bengali".
- Same session switching call type between turns → no `transaction.lookup` in voice turn.

---

### Task 1: Mock transaction tool and skill

**Files:**
- Create: `agents/tools/mock_transaction.py`, `assets/mocks/transactions.json`
- Create: `assets/prompts/skills/transaction/lookup/voice/lookup_en.md`, `lookup_common.md`, symlinks `lookup_{bn,gu,hi,kn,ml,mr,od,pa,ta,te}.md -> lookup_common.md` (catalog validates every agent language)
- Modify: `agents/tools/__init__.py` (+1 `Tool`), `assets/prompts/manifest.yaml` (skill `transaction.lookup`, `tools: [mock_transaction_lookup]`; not added to chat/voice lists)
- Test: `tests/test_mock_transaction.py`

**Interfaces:**
- Produces: `async def mock_transaction_lookup(ctx: RunContext[FarmerContext], transaction_id: str) -> dict` → `{"status": "found", "record": {id, type, status, amount, date, next_step}}` or `{"status": "not_found", "transaction_id": <normalised>}`. Skill blocks: `route`, `workflow`.

- [ ] Failing tests: `test_lookup_known_id`, `test_lookup_normalises_id`, `test_lookup_unknown_id`, `test_not_enabled_for_chat_or_voice`.
- [ ] Implement; run tests + `tests/test_skills.py tests/test_prompt_structure.py tests/test_prompt_language_contract.py`, PASS.
- [ ] Commit `feat(tools): mock transaction lookup skill`.

### Task 2: Assistant agent and prompts

**Files:**
- Modify: `assets/prompts/manifest.yaml` (agent `assistant`: copy of voice's block with `prompt_dir/prompt_stem: assistant`, minus `feedback.collect`, plus `transaction.lookup`)
- Create: `assets/prompts/assistant/assistant_{en,hi,ta,kn,mr,te,ml}.md`, `assistant_common.md`, symlinks for bn, gu, pa, od
- Test: `tests/test_assistant_profile.py`

**Interfaces:**
- Consumes: Task 1 blocks via `skill_part('transaction.lookup', 'route'|'workflow')`.
- Produces: agent id `assistant`; common prompt reads `{{reply_language}}`.

- [ ] Failing tests: `test_assistant_renders_all_languages` (11 codes), `test_assistant_prompt_has_no_call_wording` (en, hi, common), `test_assistant_excludes_feedback`, `test_voice_render_unchanged` (golden snapshot of voice render for all 11 languages taken before the change).
- [ ] Derive each language prompt from `voice_{lang}.md` by the spec's cuts; common from en with `Reply in {{reply_language}}`.
- [ ] Run, PASS. Commit `feat(prompts): assistant profile prompts`.

### Task 3: Pick the profile per request

**Files:**
- Modify: `app/voice/router.py` (optional header), `app/voice/completions.py` (pass `agent`), `app/voice/service.py:181` (`SkillState(agent=agent)`), `agents/voice.py` (context `reply_language`), `app/voice/languages.py` (+name map)
- Test: `tests/test_voice_surface.py`, `tests/test_assistant_profile.py`

**Interfaces:**
- Produces: header `X-Call-Type` (default `voice`; `voice|assistant` after strip+lower; else 400); kwarg `agent: str = VOICE_AGENT` on the stream/response/service functions; `reply_language_name(code: str) -> str` (`od` → `Odia`).

- [ ] Failing tests: `test_call_type_default_voice`, `test_call_type_assistant_selects_agent`, `test_call_type_invalid_400`, `test_switching_call_type_drops_assistant_skills`, `test_assistant_never_ends_interaction`.
- [ ] Implement; run full voice + skills suites, PASS.
- [ ] Commit `feat(voice): X-Call-Type selects assistant profile`.

### Task 4: Docs and live probe

- [ ] `docs/skills.md`: assistant agent, symlink fallback, `X-Call-Type`. Handbook 008 note with what was not verified.
- [ ] Live probe via `backend-dev/backend.sh bh`: en + hi assistant turn with fixture ID, one "thanks", one voice turn without header; quote output.
- [ ] Commit `docs: assistant profile`.
