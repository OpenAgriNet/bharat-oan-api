"""Voice calls (app/voice): the ported voice-oan-api flow on the shared tools and skills tree.

All model responses are scripted (FunctionModel); no network, Redis or Gemma.
"""
import atexit
import hashlib
import shutil
import json
import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import jwt
import pytest
import tempfile
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic_ai import ModelRetry
from pydantic_ai.models.function import DeltaToolCall, FunctionModel

ROOT = Path(__file__).resolve().parents[1]

# Self-contained: an ephemeral JWT key pair and placeholder model settings (never contacted).
_PRIVATE_KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)
_KEY_DIR = Path(tempfile.mkdtemp(prefix='voice-surface-test-'))
atexit.register(shutil.rmtree, _KEY_DIR, ignore_errors=True)
(_KEY_DIR / 'public.pem').write_bytes(_PRIVATE_KEY.public_key().public_bytes(
    serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo))
TEST_ENV = {
    'JWT_PUBLIC_KEY_PATH': str(_KEY_DIR / 'public.pem'),
    'AGRINET_GEMMA_BASE_URL': 'http://unused.invalid/v1', 'AGRINET_GEMMA_MODEL_NAME': 'offline-test',
    'AGRINET_GEMMA_API_KEY': 'unused', 'AGRINET_ROUTING_ENABLED': 'false',
    'AGRINET_PROPORTION_GEMMA_VLLM': '100', 'AGRINET_PROPORTION_AZURE_GPT54_MINI': '0',
    'VOICE_PROPORTION_GEMMA_VLLM': '100', 'VOICE_PROPORTION_AZURE_GPT54_MINI': '0',
    'AZURE_GPT54_MINI_BASE_URL': 'http://unused.invalid/v1', 'AZURE_GPT54_MINI_API_KEY': 'unused',
    'AZURE_GPT56_LUNA_BASE_URL': 'http://unused.invalid/v1', 'AZURE_GPT56_LUNA_API_KEY': 'unused',
    'AZURE_OPENAI_DEPLOYMENT_NAME': 'unused', 'AZURE_OPENAI_ENDPOINT': 'http://unused.invalid',
    'AZURE_OPENAI_API_KEY': 'unused', 'AZURE_OPENAI_API_VERSION': '2024-01-01',
    'BHARAT_AI_GRID_MODEL_NAME': 'unused', 'BHARAT_AI_GRID_BASE_URL': 'http://unused.invalid/v1',
    'BHARAT_AI_GRID_API_KEY': 'unused',
}


@pytest.fixture(autouse=True)
def hermetic(monkeypatch):
    from app.config import settings
    for name, value in TEST_ENV.items():
        monkeypatch.setenv(name, value)
    monkeypatch.setattr(settings, 'jwt_public_key_path', TEST_ENV['JWT_PUBLIC_KEY_PATH'])
    if 'app.voice.auth' in sys.modules:  # loaded earlier in this process with another key
        monkeypatch.setattr(sys.modules['app.voice.auth'], 'public_key', _PRIVATE_KEY.public_key())
LANGS = ['bn', 'en', 'gu', 'hi', 'kn', 'ml', 'mr', 'od', 'pa', 'ta', 'te']

# sha256 of voice-oan-api bh-voice-dev (f835915) prompts rendered with render_prompt(SkillState(), lang, CONTEXT):
# the port must give voice exactly the same system prompt (FFS off = _0, on = _1).
VOICE_OAN_API_PROMPTS = {
    'bn_0': '84e4646d73a6ddb83e581f285b64efcb6cd701785bbfcbb74d1e21aa6b4b04a5',
    'bn_1': 'e30e933a06817c5a9d6918ae3bc90e1f2fa919f017a7efd66ee1cc2773443d9f',
    'en_0': 'a65c6bc593c543bf27501f49ac0badf01258f5f2ab7fe5860af80ba304a407b3',
    'en_1': '2581784b7b30fd19c14164f3f450598e7b5c51f2a68870b1514bc9477362660b',
    'gu_0': 'b99d0f385de4df3cdb7d8cf15c309b667d8489ff05e713b89a5f617d3a846525',
    'gu_1': '52fab3e5a667300b436df3e24d1bce15c998ba0a756964e7802b48e8ab3bea29',
    'hi_0': '7caabe55d98d6c78d0db1ee7b6e738d2c5e5a884af2a79e2eebfb436c7da115e',
    'hi_1': '3f06fb7b2f21ca6555721e93d09831fa8d97ebeb88cd0c8320b7e1c84eb484d4',
    'kn_0': '2042f3c48f878f2028e7148e7049aefe4273f656eda9756cd331c9f81a452fb4',
    'kn_1': '45212b0ee96807b762543a0b1571bf69b25d2c92c9f88dea121cbb55fdddd7fe',
    'ml_0': '5ea61dcc1bafc5931400c26edb48fe40f57968b6dcb4828ef6e7eb05a3c68649',
    'ml_1': '7fcd53457f54cac8b66a5913720cbeb1ca4813bcc9da86688b1c491bad8bc79c',
    'mr_0': 'c3cc2884c4af76dfb2125d499145481196f08b5abea8b9eaa281b743a7800de3',
    'mr_1': '53293b9dbad57b0305610ad7a8e4cc0a768af7b8732b5e659675332e079859e6',
    'od_0': '480b08ffd2522bdbfeed12e8c077c7e89bd6429125a3fea910d3b0aec117924a',
    'od_1': 'b644b2953b0d45c6e61b269cc134a88b8bcfdf068e4a96e5de98311b8dd968f6',
    'pa_0': '88281ab30b259463078572fa36f7e186ef36517fa71cce3d4e7b0581177539ac',
    'pa_1': 'af82e11c393ef90c6d440567cfd088df1192dc37f5afacb21e3b1cd8aefa338e',
    'ta_0': 'd907672819c7d2ab58d69d4c4bf4a75cbdbe1b59f643b1e4856c4d23ad51ccbe',
    'ta_1': 'fb2544d0122f134be4d9047ec9b2b6556f4658ce0db9223a73587189ad095bb4',
    'te_0': '65bcac00da798869d7ce494be65a31c92a385a8b72246bebd3e1f2376eeb178d',
    'te_1': 'fd64f1b2591c4133339de5435a78d86fb0f66aa80d3dc1e7065166929a978812',
}
CONTEXT = {'today_date': 'Tuesday, 01 December 2026', 'agristack_status': 'not_logged_in',
           'vector_schemes_bullets': '- **PM-KISAN** (PMKISAN)', 'vector_schemes_identifiers': 'PMKISAN',
           'vector_scheme_count': 1}


@pytest.mark.parametrize('ffs', [False, True])
@pytest.mark.parametrize('lang', LANGS)
def test_voice_prompt_is_byte_identical_to_voice_oan_api(lang, ffs):
    from agents.skill_policy import SkillState
    from agents.skills import render_prompt
    prompt = render_prompt(SkillState(agent='voice'), lang, {**CONTEXT, 'ffs_enabled': ffs})
    assert hashlib.sha256(prompt.encode()).hexdigest() == VOICE_OAN_API_PROMPTS[f'{lang}_{int(ffs)}']


def test_voice_tools_are_the_shared_tools_plus_call_feedback():
    from agents.skill_policy import SkillState
    from agents.tools import TOOLS
    voice, chat = SkillState(agent='voice'), SkillState()
    assert voice.allowed_tools <= {tool.name for tool in TOOLS}
    assert 'submit_feedback' in voice.allowed_tools and 'submit_feedback' not in chat.allowed_tools
    assert 'analyze_crop_image' not in voice.allowed_tools  # a call cannot send a photo (crop.image is off)


def _surface(env):
    """Import main in a fresh interpreter with this deployment's env; report routes and voice imports."""
    code = ("import sys, main\n"
            "app = main.app\n"
            "while not hasattr(app, 'openapi'): app = app.app\n"
            "paths = set(app.openapi()['paths'])\n"
            "print(any(p.startswith('/api/chat') for p in paths), '/api/v1/chat/completions' in paths,"
            " 'agents.voice' in sys.modules, 'app.routers.chat' in sys.modules)")
    result = subprocess.run([sys.executable, '-c', code], cwd=ROOT, env={**os.environ, **TEST_ENV, **env},
                            capture_output=True, text=True, timeout=120)
    assert result.returncode == 0, result.stderr[-2000:]
    return result.stdout.strip().splitlines()[-1]


def test_chat_deployment_serves_chat_only_and_never_imports_voice():
    assert _surface({'CHAT_ROUTE_ENABLED': 'true', 'VOICE_ROUTE_ENABLED': 'false'}) == 'True False False True'


def test_voice_deployment_serves_voice_only_and_never_imports_chat_routers():
    assert _surface({'CHAT_ROUTE_ENABLED': 'false', 'VOICE_ROUTE_ENABLED': 'true'}) == 'False True True False'


@pytest.mark.parametrize('unset,skip,needed', [
    ('VOICE_PROPORTION', {'voice'}, 'voice'),  # a chat deployment needs no voice settings
    ('AGRINET_PROPORTION', {'agrinet', 'moderation', 'suggestions'}, 'agrinet'),  # and a voice one no chat ones
])
def test_startup_validates_only_the_served_surfaces_model_use_cases(monkeypatch, unset, skip, needed):
    from agents.model_registry import ModelRegistry
    for name in TEST_ENV:
        if name.startswith(unset):
            monkeypatch.setenv(name, '')
    registry = ModelRegistry()
    registry.validate(skip=frozenset(skip))
    with pytest.raises(ValueError, match=f"'{needed}': proportions are empty"):
        registry.validate()


class MemoryCache:
    def __init__(self):
        self.values = {}

    async def get(self, key, namespace=None):
        return self.values.get((namespace, key))

    async def set(self, key, value, ttl=None, namespace=None):
        self.values[(namespace, key)] = value


@pytest.fixture
def call(monkeypatch):
    """The voice route with a scripted model: call.script = one reply per model request (str, a list of streamed
    chunks, or ('tool', name, args))."""
    import agents.voice as voice_agent_module
    import app.voice.history as history
    import app.voice.router as router
    import app.voice.service as service
    from app.config import settings
    monkeypatch.delenv('TELEMETRY_API_URL', raising=False)
    monkeypatch.setattr(settings, 'voice_auth_enabled', False)
    monkeypatch.setattr(settings, 'voice_delay_message_enabled', False)
    monkeypatch.setattr(history, 'cache', MemoryCache())

    async def no_state(session_id):
        return {}

    async def save(deps):
        return None
    monkeypatch.setattr(router, 'load_state', no_state)
    monkeypatch.setattr(service, 'save_changed_state', save)
    monkeypatch.setattr(voice_agent_module, 'format_vector_schemes_prompt_block',
                        lambda: {'vector_schemes_bullets': '', 'vector_schemes_identifiers': '', 'vector_scheme_count': 0})
    state = SimpleNamespace(script=[], requests=0, prompts=[], tools=[])

    async def stream(messages, info):
        state.requests += 1
        state.prompts.append(messages)
        state.tools.append({tool.name for tool in info.function_tools})
        reply = state.script.pop(0)
        if isinstance(reply, tuple):
            _, name, args = reply
            yield {0: DeltaToolCall(name=name, json_args=json.dumps(args))}
        else:
            for chunk in ([reply] if isinstance(reply, str) else reply):
                yield chunk
    model = FunctionModel(stream_function=stream)

    class Router:
        async def resolve(self, use_case, session_id, has_history=False):
            return SimpleNamespace(route='scripted', source='test')

        async def store(self, *args):
            return None
    monkeypatch.setattr(service, 'get_model_router', lambda: Router())
    monkeypatch.setattr(service, 'get_registry', lambda: SimpleNamespace(
        get_model=lambda alias: model, get_fallback_alias=lambda alias: None,
        get_fallback_errors=lambda alias: (), get_timeout=lambda use_case: 30))
    import app.assistant.router as assistant_router
    app = FastAPI()
    app.include_router(router.router, prefix='/api')
    app.include_router(assistant_router.router, prefix='/api')
    state.client = TestClient(app)
    state.headers = {'X-Tenant-ID': 't', 'X-User-ID': 'u', 'X-Session-ID': 's1', 'X-Language': 'hi'}
    return state


def _frames(response):
    out = []
    for line in response.text.splitlines():
        if line.startswith('data:') and line[5:].strip() != '[DONE]':
            for choice in json.loads(line[5:])['choices']:
                if choice.get('delta', {}).get('content'):
                    out.append(json.loads(choice['delta']['content']))
    return out


def test_stream_sends_cumulative_spoken_json_with_the_first_turn_notices(call):
    from app.voice.languages import get_language
    call.script = [['नमस्ते', ' किसान भाई।']]
    response = call.client.post('/api/v1/chat/completions', headers=call.headers,
                                json={'model': 'x', 'stream': True, 'messages': [{'role': 'user', 'content': 'नमस्ते'}]})
    assert response.status_code == 200 and response.text.rstrip().endswith('data: [DONE]')
    frames = _frames(response)
    notices = get_language('hi').hold_message + ' ' + get_language('hi').recording_disclaimer
    assert frames[0] == {'audio': notices, 'end_interaction': False, 'language': 'hi'}
    assert frames[-1]['audio'] == notices + ' नमस्ते किसान भाई।'  # every frame carries the whole reply so far
    assert all(f['audio'].startswith(notices) for f in frames)


def test_second_turn_has_no_notices_and_odia_keeps_sarvams_code(call):
    call.headers['X-Language'] = 'od'
    call.script = ['ପ୍ରଥମ', 'ଦ୍ୱିତୀୟ']
    body = {'model': 'x', 'stream': True, 'messages': [{'role': 'user', 'content': 'ନମସ୍କାର'}]}
    call.client.post('/api/v1/chat/completions', headers=call.headers, json=body)
    frames = _frames(call.client.post('/api/v1/chat/completions', headers=call.headers, json=body))
    assert frames[-1] == {'audio': 'ଦ୍ୱିତୀୟ', 'end_interaction': False, 'language': 'od'}


def test_non_streaming_returns_the_final_json(call):
    call.script = ['Wheat price is two thousand rupees.']
    call.headers['X-Language'] = 'en'
    response = call.client.post('/api/v1/chat/completions', headers=call.headers,
                                json={'model': 'x', 'stream': False, 'messages': [{'role': 'user', 'content': 'wheat'}]})
    content = json.loads(response.json()['choices'][0]['message']['content'])
    assert content['audio'].endswith('Wheat price is two thousand rupees.') and content['language'] == 'en'


def test_a_promise_to_check_is_retried_instead_of_spoken(call):
    call.script = ['One moment please.', 'The forecast is clear skies.']
    call.headers['X-Language'] = 'en'
    response = call.client.post('/api/v1/chat/completions', headers=call.headers,
                                json={'model': 'x', 'stream': False, 'messages': [{'role': 'user', 'content': 'weather'}]})
    audio = json.loads(response.json()['choices'][0]['message']['content'])['audio']
    assert call.requests == 2 and audio.endswith('The forecast is clear skies.') and 'One moment' not in audio


def test_unknown_language_is_rejected(call):
    call.headers['X-Language'] = 'xx'
    response = call.client.post('/api/v1/chat/completions', headers=call.headers,
                                json={'model': 'x', 'messages': [{'role': 'user', 'content': 'hi'}]})
    assert response.status_code == 400


def test_bearer_token_required_when_voice_auth_is_on(call, monkeypatch):
    from app.config import settings
    monkeypatch.setattr(settings, 'voice_auth_enabled', True)
    response = call.client.post('/api/v1/chat/completions', headers=call.headers,
                                json={'model': 'x', 'messages': [{'role': 'user', 'content': 'hi'}]})
    assert response.status_code == 401
    response = call.client.post('/api/v1/chat/completions', headers={**call.headers, 'Authorization': 'Bearer forged'},
                                json={'model': 'x', 'messages': [{'role': 'user', 'content': 'hi'}]})
    assert response.status_code == 401


def test_signed_bearer_token_is_accepted_when_voice_auth_is_on(call, monkeypatch):
    from app.config import settings
    monkeypatch.setattr(settings, 'voice_auth_enabled', True)
    call.script = ['Namaste.']
    token = jwt.encode({'sub': 'sarvam'}, _PRIVATE_KEY, algorithm=settings.jwt_algorithm)
    response = call.client.post('/api/v1/chat/completions', headers={**call.headers, 'Authorization': f'Bearer {token}'},
                                json={'model': 'x', 'stream': False, 'messages': [{'role': 'user', 'content': 'hi'}]})
    assert response.status_code == 200


@pytest.mark.parametrize('env,expected', [
    ({'AUTH_ENABLED': 'false'}, False),  # voice-oan-api's name still works
    ({'AUTH_ENABLED': 'false', 'VOICE_AUTH_ENABLED': 'true'}, True),  # the new name wins
    ({}, True),
])
def test_voice_auth_switch_reads_voice_oan_apis_name_too(monkeypatch, env, expected):
    for name in ('AUTH_ENABLED', 'VOICE_AUTH_ENABLED'):
        monkeypatch.delenv(name, raising=False)
    for name, value in env.items():
        monkeypatch.setenv(name, value)
    code = 'from app.config import settings; print(settings.voice_auth_enabled)'
    result = subprocess.run([sys.executable, '-c', code], cwd=ROOT, env={**os.environ, **TEST_ENV}, capture_output=True,
                            text=True, timeout=60)
    assert result.returncode == 0, result.stderr[-2000:]
    assert result.stdout.strip().splitlines()[-1] == str(expected)


def test_feedback_ends_the_call_only_after_the_farmer_was_asked(monkeypatch):
    import agents.tools.feedback as feedback
    monkeypatch.setattr(feedback, 'post_telemetry_payload', lambda payload: None)
    deps = SimpleNamespace(feedback_prompt_seen=False, end_interaction=False, session_id='s', user_id='u')
    ctx = SimpleNamespace(deps=deps)
    with pytest.raises(ModelRetry):
        feedback.submit_feedback(ctx, feedback.FeedbackInput(feedback_type='like'))
    deps.feedback_prompt_seen = True
    feedback.submit_feedback(ctx, feedback.FeedbackInput(feedback_type='like'))
    assert deps.end_interaction is True


def test_saved_history_drops_the_ffs_snapshot_but_keeps_the_transcript():
    from pydantic_ai.messages import ModelRequest, UserPromptPart
    from agents.deps import FarmerContext
    from app.voice.history import clean_voice_history
    deps = FarmerContext(channel='voice', query='haan', session_id='s', lang_code='hi', language_code='hi',
                         ffs_context={'stage': 'otp_sent'})
    message = deps.get_user_message()
    assert message == '**User:** "haan"\n**FFS workflow:** ' + str({'stage': 'otp_sent'})
    saved = clean_voice_history([ModelRequest(parts=[UserPromptPart(content=message)])])
    assert saved[0].parts[0].content == '**User:** "haan"'


# POST /api/v1/assistant/chat/completions: the same pipeline with the assistant profile (Bharati without call
# behaviour); /api/v1/chat/completions stays the voice call.
VOICE_PATH, ASSISTANT_PATH = '/api/v1/chat/completions', '/api/v1/assistant/chat/completions'


def _post(call, text='hello', path=VOICE_PATH):
    body = {'model': 'x', 'stream': True, 'messages': [{'role': 'user', 'content': text}]}
    return call.client.post(path, headers=call.headers, json=body)


def test_voice_route_keeps_call_profile(call):
    call.headers['X-Language'] = 'en'
    call.script = ['Hello.']
    frames = _frames(_post(call))
    assert 'Where are you calling from?' in str(call.prompts[-1])
    assert 'submit_feedback' in call.tools[-1] and 'TRANSACTION LOOKUP' not in str(call.prompts[-1])
    assert frames[-1]['audio'] != 'Hello.'  # first-turn hold/recording notices still lead the reply


def test_assistant_route_selects_agent(call):
    call.headers['X-Language'] = 'en'
    call.script = ['Hello.']
    frames = _frames(_post(call, path=ASSISTANT_PATH))
    prompt = str(call.prompts[-1])
    assert 'Who runs this service?' in prompt and 'Where are you calling from?' not in prompt
    assert 'TRANSACTION LOOKUP' in prompt and 'submit_feedback' not in call.tools[-1]
    assert frames[-1] == {'audio': 'Hello.', 'end_interaction': False, 'language': 'en'}
    assert all(f['audio'] == 'Hello.' for f in frames)  # no hold message or recording disclaimer


def test_assistant_route_non_streaming(call):
    call.headers['X-Language'] = 'en'
    call.script = ['Hello.']
    body = {'model': 'x', 'stream': False, 'messages': [{'role': 'user', 'content': 'hello'}]}
    response = call.client.post(ASSISTANT_PATH, headers=call.headers, json=body)
    assert response.status_code == 200 and 'Hello.' in response.text and 'end_interaction' in response.text
    assert 'TRANSACTION LOOKUP' in call.prompts[-1][-1].instructions


def test_assistant_route_bengali_prompt_names_the_language(call):
    call.headers['X-Language'] = 'bn'
    call.script = ['নমস্কার']
    _post(call, path=ASSISTANT_PATH)
    assert 'বাংলায় উত্তর দিন' in str(call.prompts[-1])  # the Bengali prompt, not English


def test_assistant_route_rejects_bad_language(call):
    call.headers['X-Language'] = 'zz'
    assert _post(call, path=ASSISTANT_PATH).status_code == 400


def test_assistant_route_skips_delay_apology(call, monkeypatch):
    from app.config import settings
    from app.assistant.profile import _ProfileSettings, assistant_profile
    monkeypatch.setattr(settings, 'voice_delay_message_enabled', True)
    proxy = _ProfileSettings(settings)
    assert proxy.voice_delay_message_enabled is True  # voice request: unchanged
    with assistant_profile():
        assert proxy.voice_delay_message_enabled is False and proxy.app_name == settings.app_name
    assert proxy.voice_delay_message_enabled is True  # reset after the request


def test_switching_routes_drops_assistant_skills(call):
    call.headers['X-Language'] = 'en'
    call.script = ['Your seed order is out for delivery.', 'Hello again.']
    _post(call, 'order OR1024', path=ASSISTANT_PATH)
    assert 'TRANSACTION LOOKUP' in call.prompts[-1][-1].instructions
    _post(call, 'hello')
    # The current turn's instructions are voice's again (older turns keep theirs in history).
    current = call.prompts[-1][-1].instructions
    assert 'TRANSACTION LOOKUP' not in current and 'Where are you calling from?' in current
    assert 'submit_feedback' in call.tools[-1]


def test_assistant_never_ends_interaction(call):
    call.headers['X-Language'] = 'en'
    call.script = ['Happy to help.', 'Anytime, I am here whenever you need help.']
    _post(call, 'hello', path=ASSISTANT_PATH)
    frames = _frames(_post(call, 'thanks, bye', path=ASSISTANT_PATH))
    assert frames[-1]['end_interaction'] is False
    assert all('submit_feedback' not in tools for tools in call.tools)


def test_assistant_hooks_fail_loudly_if_voice_service_renames(monkeypatch):
    import pytest as _pytest
    import app.voice.service as service
    from app.assistant import profile
    monkeypatch.delattr(service, '_turn_prefix')
    with _pytest.raises(RuntimeError, match='_turn_prefix'):
        profile.install()
