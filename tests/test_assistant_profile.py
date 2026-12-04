"""Assistant profile: Bharati's voice persona and skills without call behaviour (see docs/skills.md)."""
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
    r'|కాల్ ముగి|ఫోన్ చేస్తున్నారు|കോൾ അവസാനിപ്പി|എവിടെ നിന്നാണ് വിളിക്കുന്നത്'
    r'|কল শেষ|কোথা থেকে ফোন|કૉલ સમાપ્ત|ક્યાંથી ફોન|କଲ୍ ଶେଷ|କେଉଁଠାରୁ ଫୋନ୍|ਕਾਲ ਸਮਾਪਤ|ਕਿੱਥੋਂ ਫ਼ੋਨ',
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
    assert 'TRANSACTION LOOKUP AND BOOKING' in prompt and 'OR1024' in prompt and 'BK4401' in prompt


@pytest.mark.parametrize('lang', LANGS)
def test_assistant_prompt_has_no_call_wording(lang):
    # The assistant's own prompt files. Shared voice skill texts are left as they are (the FFS one forbids
    # "automatically end the call"); the rendered prompt must still carry no feedback/closing protocol.
    match = CALL_WORDING.search(_assistant_file(lang))
    assert not match, match
    prompt = _render(lang)
    assert 'submit_feedback' not in prompt and 'Thank you for calling' not in prompt


@pytest.mark.parametrize('lang', LANGS)
def test_call_wording_check_catches_the_voice_prompt(lang):
    assert CALL_WORDING.search((PROMPTS / f'voice/voice_{lang}.md').read_text())


# Real-user status and booking skills (OTP or ID checks on real records) are not in the demo assistant.
REAL_USER_SKILLS = {'status.context', 'soil_health.status', 'pm_kisan.status', 'pm_kisan.grievances', 'pmfby.status',
                    'pmfby.grievances', 'smam.status', 'bihar_schemes.status', 'aif.status', 'kcc.status',
                    'khc.grievances', 'ffs.booking', 'feedback.collect'}


def test_assistant_skills_are_advisory_plus_sandbox():
    from agents.skill_policy import SkillState
    state = SkillState(agent='assistant')
    voice = SkillState(agent='voice')
    assert state.permitted == (voice.permitted - REAL_USER_SKILLS) | {'transaction.lookup'}
    assert 'transaction.lookup' in state.active
    for tool in ('initiate_pm_kisan_status_check', 'check_pmfby_status_with_otp', 'pmkisan_grievance_send_otp',
                 'check_shc_status', 'ffs_send_otp', 'submit_feedback'):
        assert tool in voice.allowed_tools and tool not in state.allowed_tools, tool


@pytest.mark.parametrize('lang', LANGS)
def test_assistant_prompt_has_no_real_user_status_tools(lang):
    prompt = _render(lang)
    for tool in ('initiate_pm_kisan_status_check', 'check_pmfby_status_with_otp', 'pmkisan_grievance_send_otp',
                 'check_shc_status', 'ffs_send_otp', 'submit_feedback'):
        assert tool not in prompt, (lang, tool)
    assert 'supersede older statements' not in prompt


@pytest.mark.parametrize('lang', [lang for lang in LANGS if lang != 'en'])
def test_assistant_prompt_is_in_its_own_language(lang):
    # Every non-English prompt is written in its language: title and session-language rule included.
    text = _assistant_file(lang)
    letters = [c for c in text if c.isalpha()]
    assert sum(ord(c) > 127 for c in letters) / len(letters) > 0.5, lang
    assert not text.startswith('# BHARATI') and 'Answer every turn in' not in text, lang


def test_transaction_skill_is_one_english_file():
    # One real file; the other languages are symlinks to it (the catalog needs a file per language).
    folder = PROMPTS / 'skills/transaction/lookup/voice'
    links = {p.name: p.readlink().as_posix() for p in folder.iterdir() if p.is_symlink()}
    assert [p.name for p in folder.iterdir() if not p.is_symlink()] == ['lookup_en.md']
    assert links == {f'lookup_{lang}.md': 'lookup_en.md' for lang in LANGS if lang != 'en'}


@pytest.mark.parametrize('lang', LANGS)
def test_rule_13_sends_transactions_and_scheme_status_to_the_sandbox(lang):
    # Rule 13 sends every transaction and the farmer's own scheme status to the sandbox flow.
    rule = next(line for line in _assistant_file(lang).splitlines() if line.startswith('13. '))
    for name in ('(OR)', '(AP)', '(PY)', '(BK)', '(GR)', 'PM-KISAN', 'PMFBY', 'AIF', 'SMAM', 'TRANSACTION LOOKUP AND BOOKING'):
        assert name in rule, (lang, name)


def test_transaction_workflow_is_a_full_sandbox():
    prompt = _render('en')
    workflow = prompt[prompt.index('## TRANSACTION LOOKUP AND BOOKING'):]
    for phrase in ('Sandbox notice', 'sandbox environment', 'once per conversation', 'Never refuse', 'OR1024',
                   'AP2042', 'AP2043', 'PY3304', 'BK4401', 'GR5501', 'Book, order, apply or complain', 'BK4410',
                   'OR1030', 'AP2050', 'GR7001', 'PY3310', 'Cancel or reschedule', 'OTP', 'PM-KISAN', 'PMFBY',
                   'Sandbox rates', 'Remember', 'Not found'):
        assert phrase in workflow, phrase
    assert 'needs a real, verified user' not in prompt and 'Cannot change' not in workflow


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
    assert '|\n| Check, book, order, apply for' in prompt  # previous row directly above, no blank line


@pytest.mark.parametrize('lang', LANGS)
def test_language_switch_is_confirmed_at_70_percent(lang):
    # Another language at >= 70 percent confidence: ask once in that language, switch on yes. No silent lock.
    section = _assistant_file(lang).split('\n## ')[2]  # title block, output format, session language
    bullets = [line for line in section.splitlines() if line.startswith('- ')]
    assert len(bullets) == 4 and sum('70' in b for b in bullets) == 2, lang
    assert 'set_language' in bullets[2] and '**' in bullets[1], lang
    assert 'locked session language' not in _assistant_file(lang)
