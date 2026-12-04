"""Assistant profile: Bharati's voice persona and skills without call behaviour (see docs/superpowers/specs)."""
import re

import pytest

LANGS = ['bn', 'en', 'gu', 'hi', 'kn', 'ml', 'mr', 'od', 'pa', 'ta', 'te']
CONTEXT = {'today_date': 'Tuesday, 01 December 2026', 'agristack_status': 'not_logged_in',
           'vector_schemes_bullets': '- **PM-KISAN** (PMKISAN)', 'vector_schemes_identifiers': 'PMKISAN',
           'vector_scheme_count': 1, 'ffs_enabled': True}
# Call wording in the voice prompts (en and the localized ones) that the assistant must not carry.
CALL_WORDING = re.compile(
    r'calling from|call-ending|end the call|end interaction|feedback flow|phone system|this helpline'
    r'|कहां से बोल रहे|कॉल समाप्त|फीडबैक प्रवाह|फोन सिस्टम'
    r'|அழைப்பை முடி|எங்கிருந்து அழைக்கிறீர்கள்|ಕರೆಯನ್ನು ಮುಗಿಸ|ಎಲ್ಲಿಂದ ಕರೆ|कॉल संपव|कुठून बोलत'
    r'|కాల్ ముగి|ఫోన్ చేస్తున్నారు|കോൾ അവസാനിപ്പി|എവിടെ നിന്നാണ് വിളിക്കുന്നത്',
    re.IGNORECASE)


def _render(lang, agent='assistant', reply_language='Bengali'):
    from agents.skill_policy import SkillState
    from agents.skills import render_prompt
    return render_prompt(SkillState(agent=agent), lang, {**CONTEXT, 'reply_language': reply_language})


@pytest.mark.parametrize('lang', LANGS)
def test_assistant_renders_all_languages(lang):
    prompt = _render(lang)
    assert 'mock_transaction_lookup' in prompt and 'TRANSACTION LOOKUP' in prompt


@pytest.mark.parametrize('lang', ['en', 'hi', 'ta', 'kn', 'mr', 'te', 'ml', 'common'])
def test_assistant_prompt_has_no_call_wording(lang):
    # The assistant's own prompt files. Shared voice skill texts are left as they are (the FFS one forbids
    # "automatically end the call"); the rendered prompt must still carry no feedback/closing protocol.
    from pathlib import Path
    text = (Path(__file__).resolve().parents[1] / f'assets/prompts/assistant/assistant_{lang}.md').read_text()
    assert not CALL_WORDING.search(text), CALL_WORDING.search(text)
    prompt = _render('bn' if lang == 'common' else lang)
    assert 'submit_feedback' not in prompt and 'Thank you for calling' not in prompt


@pytest.mark.parametrize('lang', ['en', 'hi', 'ta', 'kn', 'mr', 'te', 'ml'])
def test_call_wording_check_catches_the_voice_prompt(lang):
    from pathlib import Path
    text = (Path(__file__).resolve().parents[1] / f'assets/prompts/voice/voice_{lang}.md').read_text()
    assert CALL_WORDING.search(text)


def test_assistant_excludes_feedback():
    from agents.skill_policy import SkillState
    state = SkillState(agent='assistant')
    assert 'feedback.collect' not in state.permitted and 'submit_feedback' not in state.allowed_tools
    assert 'transaction.lookup' in state.active and 'mock_transaction_lookup' in state.visible
    voice = SkillState(agent='voice')
    assert state.permitted == (voice.permitted - {'feedback.collect'}) | {'transaction.lookup'}


def test_common_prompt_uses_reply_language():
    prompt = _render('bn', reply_language='Bengali')
    assert 'Answer every turn in Bengali' in prompt
    assert _render('en').count('Bengali') == 0  # en has its own prompt, locked to English


def test_transaction_skill_is_one_english_file():
    from pathlib import Path
    folder = Path(__file__).resolve().parents[1] / 'assets/prompts/skills/transaction/lookup/voice'
    assert sorted(p.name for p in folder.iterdir()) == ['lookup_en.md']
    assert 'TRANSACTION LOOKUP' in _render('hi')  # english_only: the en file serves hi


@pytest.mark.parametrize('lang', ['en', 'hi', 'ta', 'kn', 'mr', 'te', 'ml', 'common'])
def test_rule_13_scopes_transactions_and_keeps_scheme_workflows(lang):
    # Rule 13 names what the mock lookup covers and hands real scheme status to its own workflows.
    from pathlib import Path
    text = (Path(__file__).resolve().parents[1] / f'assets/prompts/assistant/assistant_{lang}.md').read_text()
    rule = next(line for line in text.splitlines() if line.startswith('13. '))
    for name in ('OR', 'AP', 'PY', 'BK', 'PM-KISAN', 'PMFBY', 'AIF', 'SMAM'):
        assert name in rule, (lang, name)


def test_transaction_workflow_covers_scope_statuses_and_limits():
    prompt = _render('en')
    workflow = prompt[prompt.index('## TRANSACTION LOOKUP'):]
    for phrase in ('What it covers', 'Not covered', 'PM-KISAN', 'hint', 'related', 'history', 'Cannot change',
                   'Several IDs', 'failed', 'rejected'):
        assert phrase in workflow, phrase
