"""Voice agent for Sarvam phone calls.

Ported from voice-oan-api agents/voice.py (bh-voice-dev f835915). Same tools and skills tree as chat: the manifest's
`voice` agent selects each skill's voice/ text and the slot layout of assets/prompts/voice/voice_{lang}.md.
"""
import re
from pydantic_ai import Agent, ModelRetry, RunContext
from pydantic_ai.settings import ModelSettings

from agents.deps import FarmerContext
from agents.skill_catalog import get_catalog
from agents.skills import SKILL_LOADER, prepare_skill_tools, render_prompt
from agents.tools import TOOLS
from agents.voice_prompt_notes import khc_service_note
from app.config import settings
from app.voice.languages import get_language
from helpers.scheme_qdrant_search import format_vector_schemes_prompt_block
from helpers.utils import get_logger, get_today_date_str

logger = get_logger(__name__)
get_catalog().validate_tools(TOOLS)

VOICE_AGENT = "voice"
# X-Call-Type: assistant — the same agent and tools with the manifest's `assistant` profile (no call behaviour).
ASSISTANT_AGENT = "assistant"
CALL_TYPES = (VOICE_AGENT, ASSISTANT_AGENT)
VOICE_USE_CASE = "voice"

# Gemma sometimes narrates a tool call ("I will check the details. One moment
# please.") and ends the turn without calling the tool, so the caller hears a
# promise that never resolves. Only short replies are checked: a real answer
# can legitimately contain words like "wait" ("wait two days after spraying").
_HOLD_MESSAGE_RE = re.compile(
    r"\b(one|a) moment\b|please wait|hold on|bear with me"
    r"|(i will|let me) (check|find|fetch|get|look|retrieve|provide|pull|share)"
    r"|एक (क्षण|पल)|कृपया प्रतीक्षा|प्रतीक्षा करें|रुकिए|इंतज़ार करें|इंतजार करें"
    r"|मैं .{0,20}(देखती|खोजती|निकालती|लाती) हूं",
    re.IGNORECASE,
)
_HOLD_MESSAGE_MAX_LEN = 200

voice_agent = Agent(
    model=None,  # app/voice/service.py passes the routed model on every run
    name="Voice Agent",
    output_type=str,
    instrument=None,
    deps_type=FarmerContext,
    retries=3,
    output_retries=3,
    tools=[*TOOLS, SKILL_LOADER],
    prepare_tools=prepare_skill_tools,
    end_strategy='exhaustive',
    model_settings=ModelSettings(
        parallel_tool_calls=True,
        timeout=30,
    )
)


@voice_agent.output_validator
def reject_hold_messages(ctx: RunContext[FarmerContext], output: str) -> str:
    audio = (output or "").strip()
    if len(audio) <= _HOLD_MESSAGE_MAX_LEN and _HOLD_MESSAGE_RE.search(audio):
        logger.warning(f"Rejected hold-message reply, retrying: {audio!r}")
        raise ModelRetry(
            "Your reply was only a promise to check and made the caller wait for an "
            "answer that never comes. Do not say you will check or ask the user to "
            "wait. Call the required tool now and answer with the actual information "
            "in this same response. Keep the conversation context: if a scheme or "
            "topic was already being discussed, answer for that same scheme or topic "
            "— do not ask the user to repeat it."
        )
    return output


@voice_agent.instructions
def get_voice_system_prompt(ctx: RunContext[FarmerContext]):
    deps = ctx.deps
    deps.skills.restore(ctx.messages)
    prompt = render_prompt(
        deps.skills, deps.language_code,
        context={
            'today_date': get_today_date_str(),
            'ffs_enabled': bool(settings.ffs_base_url),
            'agristack_status': deps.agristack_status,
            # Only the assistant's common prompt (bn, gu, pa, od) reads it; voice prompts ignore it.
            'reply_language': get_language(deps.language_code).name,
            **format_vector_schemes_prompt_block(),
        },
    )
    if 'khc.grievances' in deps.skills.permitted:
        prompt += khc_service_note(ctx.messages, current_query=deps.query)
    return prompt
