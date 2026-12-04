"""Assistant profile on the voice surface (X-Call-Type: assistant).

The same voice_agent, tools and streaming as a voice call, with the manifest's `assistant` agent: Bharati's
skills without call behaviour (no hold/recording notices, delay apology, feedback or end of call).
"""
from agents.voice import VOICE_AGENT

ASSISTANT_AGENT = "assistant"
CALL_TYPES = (VOICE_AGENT, ASSISTANT_AGENT)
