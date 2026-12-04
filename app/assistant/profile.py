"""Assistant profile: Bharati's voice skills without call behaviour, served by the unchanged voice pipeline.

The voice service (app/voice/service.py) always builds the `voice` skill profile and speaks the call notices (hold
message and recording disclaimer on the first turn, delay apology on slow tools). For a request marked as
assistant (see `assistant_profile`), three of its module names are wrapped so that it uses the manifest's
`assistant` agent instead and skips those notices. Voice requests never set the marker and behave exactly as
before.

The marker is a context variable that is set only while the voice handler runs and while each streamed chunk is
produced, and reset right after, so it never leaks into another request.
"""
from contextlib import contextmanager
from contextvars import ContextVar

ASSISTANT_AGENT = "assistant"
# Names in app.voice.service this module wraps. install() fails at startup if one is renamed upstream.
HOOKED_NAMES = ("SkillState", "_turn_prefix", "settings")

_profile: ContextVar[str | None] = ContextVar("voice_profile", default=None)


@contextmanager
def assistant_profile():
    """Run the enclosed code as an assistant request."""
    token = _profile.set(ASSISTANT_AGENT)
    try:
        yield
    finally:
        _profile.reset(token)


class AssistantStream:
    """Wraps a streamed response body so that each chunk is produced as an assistant request."""

    def __init__(self, body):
        self._body = body.__aiter__()

    def __aiter__(self):
        return self

    async def __anext__(self):
        with assistant_profile():
            return await self._body.__anext__()

    async def aclose(self):
        """Pass a client disconnect on to the voice stream."""
        close = getattr(self._body, "aclose", None)
        if close:
            await close()


def is_assistant() -> bool:
    return _profile.get() == ASSISTANT_AGENT


class _ProfileSettings:
    """The app settings, with the delay apology off for assistant requests."""

    def __init__(self, settings):
        self._settings = settings

    def __getattr__(self, name):
        if name == "voice_delay_message_enabled" and is_assistant():
            return False
        return getattr(self._settings, name)


def install() -> None:
    """Wrap the voice service's skill profile and call notices once (idempotent)."""
    import app.voice.service as service

    missing = [name for name in HOOKED_NAMES if not hasattr(service, name)]
    if missing:
        raise RuntimeError(f"app.voice.service no longer has {missing}: update app/assistant/profile.py")
    if getattr(service, "_assistant_profile_installed", False):
        return
    skill_state, turn_prefix = service.SkillState, service._turn_prefix

    def profile_skill_state(*args, **kwargs):
        if is_assistant():
            kwargs["agent"] = ASSISTANT_AGENT
        return skill_state(*args, **kwargs)

    def profile_turn_prefix(*args, **kwargs):
        return "" if is_assistant() else turn_prefix(*args, **kwargs)

    service.SkillState = profile_skill_state
    service._turn_prefix = profile_turn_prefix
    service.settings = _ProfileSettings(service.settings)
    service._assistant_profile_installed = True
