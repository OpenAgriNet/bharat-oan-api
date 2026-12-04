"""Assistant profile: Bharati's voice persona and skills without call behaviour (see docs/superpowers/specs)."""
import re
from functools import lru_cache
from pathlib import Path

import pytest

from tests.test_voice_surface import CONTEXT as VOICE_CONTEXT, LANGS

PROMPTS = Path(__file__).resolve().parents[1] / 'assets/prompts'
CONTEXT = {**VOICE_CONTEXT, 'ffs_enabled': True}
# Call wording in the voice prompts (en and the localized ones) that the assistant must not carry.
CALL_WORDING = re.compile(
    r'calling from|call-ending|end the call|end interaction|feedback flow|phone system|this helpline'
    r'|कहां से बोल रहे|कॉल समाप्त|फीडबैक प्रवाह|फोन सिस्टम'
    r'|அழைப்பை முடி|எங்கிருந்து அழைக்கிறீர்கள்|ಕರೆಯನ್ನು ಮುಗಿಸ|ಎಲ್ಲಿಂದ ಕರೆ|कॉल संपव|कुठून बोलत'
    r'|కాల్ ముగి|ఫోన్ చేస్తున్నారు|കോൾ അവസാനിപ്പി|എവിടെ നിന്നാണ് വിളിക്കുന്നത്',
    re.IGNORECASE)


@lru_cache(maxsize=None)
def _render(lang):
    from agents.skill_policy import SkillState
    from agents.skills import render_prompt
    return render_prompt(SkillState(agent='assistant'), lang, CONTEXT)


def _assistant_file(lang):
    return (PROMPTS / f'assistant/assistant_{lang}.md').read_text()


@pytest.mark.parametrize('lang', LANGS)
def test_assistant_renders_all_languages(lang):
    prompt = _render(lang)
    assert 'TRANSACTION LOOKUP' in prompt and 'OR1024' in prompt and 'BK4401' in prompt


@pytest.mark.parametrize('lang', LANGS)
def test_assistant_prompt_has_no_call_wording(lang):
    # The assistant's own prompt files. Shared voice skill texts are left as they are (the FFS one forbids
    # "automatically end the call"); the rendered prompt must still carry no feedback/closing protocol.
    match = CALL_WORDING.search(_assistant_file(lang))
    assert not match, match
    prompt = _render(lang)
    assert 'submit_feedback' not in prompt and 'Thank you for calling' not in prompt


@pytest.mark.parametrize('lang', ['en', 'hi', 'ta', 'kn', 'mr', 'te', 'ml'])
def test_call_wording_check_catches_the_voice_prompt(lang):
    assert CALL_WORDING.search((PROMPTS / f'voice/voice_{lang}.md').read_text())


def test_assistant_excludes_feedback():
    from agents.skill_policy import SkillState
    state = SkillState(agent='assistant')
    assert 'feedback.collect' not in state.permitted and 'submit_feedback' not in state.allowed_tools
    assert 'transaction.lookup' in state.active
    voice = SkillState(agent='voice')
    assert state.permitted == (voice.permitted - {'feedback.collect'}) | {'transaction.lookup'}


@pytest.mark.parametrize('lang,name', [('bn', 'Bengali'), ('gu', 'Gujarati'), ('pa', 'Punjabi'), ('od', 'Odia')])
def test_english_prompts_name_their_session_language(lang, name):
    # bn, gu, pa, od: the English text with the session language written in.
    assert f'Answer every turn in {name}' in _render(lang)


def test_transaction_skill_is_one_english_file():
    # One real file; the other languages are symlinks to it (the catalog needs a file per language).
    folder = PROMPTS / 'skills/transaction/lookup/voice'
    links = {p.name: p.readlink().as_posix() for p in folder.iterdir() if p.is_symlink()}
    assert [p.name for p in folder.iterdir() if not p.is_symlink()] == ['lookup_en.md']
    assert links == {f'lookup_{lang}.md': 'lookup_en.md' for lang in LANGS if lang != 'en'}


@pytest.mark.parametrize('lang', LANGS)
def test_rule_13_scopes_transactions_and_keeps_scheme_workflows(lang):
    # Rule 13 names what the mock lookup covers and hands real scheme status to its own workflows.
    rule = next(line for line in _assistant_file(lang).splitlines() if line.startswith('13. '))
    for name in ('OR', 'AP', 'PY', 'BK', 'PM-KISAN', 'PMFBY', 'AIF', 'SMAM'):
        assert name in rule, (lang, name)


def test_transaction_workflow_covers_scope_records_and_limits():
    prompt = _render('en')
    workflow = prompt[prompt.index('## TRANSACTION LOOKUP'):]
    for phrase in ('What it covers', 'Not covered', 'PM-KISAN', 'Records', 'OR1024', 'AP2042', 'AP2043', 'PY3304',
                   'BK4401', 'only these', 'Cannot change', 'Several IDs', 'failed', 'rejected'):
        assert phrase in workflow, phrase


def test_transaction_skill_is_prompt_only():
    # No tool: the mock records live in the skill text.
    from agents.skill_catalog import get_catalog
    from agents.skill_policy import SkillState
    from agents.tools import TOOLS
    assert get_catalog().manifest.skills['transaction.lookup'].tools == []
    assert not any('transaction' in tool.name for tool in TOOLS)
    for agent in ('chat', 'voice'):
        assert 'transaction.lookup' not in SkillState(agent=agent).permitted


@pytest.mark.parametrize('lang', LANGS)
def test_transaction_route_is_inside_the_tool_table(lang):
    prompt = _render(lang)
    assert '|\n| Status of an order, application' in prompt  # previous row directly above, no blank line
