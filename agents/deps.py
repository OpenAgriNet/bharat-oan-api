from typing import Any, Literal, Optional
from pydantic import BaseModel, Field, model_validator
from langcodes import Language
from agents.skill_policy import SkillState
from app.services.session_state import SESSION_STATE_LABEL, render_state


class FarmerContext(BaseModel):
    """Context for the farmer agent.
    
    Args:
        query (str): The user's question.
        lang_code (str): The language code of the user's question.
        session_id (str): The session ID for the conversation.
        moderation_str (Optional[str]): The moderation result of the user's question.
        latitude (Optional[float]): User's latitude for geocoding.
        longitude (Optional[float]): User's longitude for geocoding.


    Example:
        **User:** "What is the weather in Mumbai?"
        **Selected Language:** Hindi
        **Moderation Compliance:** "Valid Agricultural (This is a valid agricultural question.)"
    """
    skills: SkillState = Field(default_factory=SkillState)
    # Which surface serves this turn: chat (web/app) or voice (a Sarvam phone call, app/voice).
    channel: Literal["chat", "voice"] = "chat"
    # Sections saved by tools (app.services.session_state); tools update it through remember().
    session_state: dict[str, dict[str, Any]] = Field(default_factory=dict, exclude=True)
    session_state_changed: set[str] = Field(default_factory=set, exclude=True)
    query: str = Field(description="The user's question.")
    lang_code: str = Field(description="The language code of the user's question.", default='hi')
    session_id: str = Field(description="The session ID for the conversation.")
    question_id: str = Field(
        default="",
        description="Question ID (qid) from the chat API for telemetry correlation.",
    )
    moderation_str: Optional[str] = Field(default=None, description="The moderation result of the user's question.")
    latitude: Optional[float] = Field(default=None, description="User's latitude for geocoding.")
    longitude: Optional[float] = Field(default=None, description="User's longitude for geocoding.")
    agristack_status: Literal["not_logged_in", "no_consent", "consent"] = Field(
        default="not_logged_in",
        description="AgriStack login state for this session (see assets/prompts/skills/agristack/profile/).",
    )
    @model_validator(mode='after')
    def _skip_agristack_preload_when_not_logged_in(self):
        # Without an AgriStack login the AgriStack skill only says "ignore AgriStack", yet its tool names in the
        # prompt made the model try hidden tools (combined eval 2026-11-23, units 2178/2180).
        if self.agristack_status == "not_logged_in":
            self.skills.skip_preload.add("agristack.profile")
        return self

    npss_used: bool = Field(default=False, description="Whether NPSS image analysis was used in this turn.")
    npss_source_name: Optional[str] = Field(default=None, description="Official NPSS source name.")
    npss_source_owner: Optional[str] = Field(default=None, description="Official NPSS source owner.")
    npss_source_url: Optional[str] = Field(default=None, description="Official NPSS source URL.")
    npss_raw_result: Optional[dict[str, Any]] = Field(default=None, description="Raw NPSS API result for this turn.")

    # Advisory chunks this turn answered from ({pop_id, provider_id, chunk_id, section, doc_id}) and the farmer
    # question they answer ({question, question_qid}); see advisory_trace_metadata.
    advisory_answers: list[dict[str, Any]] = Field(default_factory=list, exclude=True)
    advisory_question: dict[str, Any] = Field(default_factory=dict, exclude=True)

    def advisory_trace_metadata(self) -> dict[str, Any]:
        """Trace metadata naming the ICAR advisories (POP_ID) and providers the answer used; empty when none.

        Flat lists are for filtering; `advisory_answers` keeps each POP_ID paired with the chunk that answered.
        """
        if not self.advisory_answers:
            return {}
        unique = lambda key: list(dict.fromkeys(a[key] for a in self.advisory_answers if a.get(key)))
        answers = {a.get("chunk_id"): {k: a.get(k) for k in ("pop_id", "provider_id", "chunk_id", "section")}
                   for a in self.advisory_answers}
        return {
            "pop_ids": unique("pop_id"),
            "provider_ids": unique("provider_id"),
            "advisory_chunk_ids": unique("chunk_id"),
            "advisory_answers": list(answers.values()),
            "advisory_question": self.advisory_question.get("question") or self.query,
            "advisory_question_qid": self.advisory_question.get("question_qid") or self.question_id,
        }

    # Voice calls only.
    user_id: str = Field(default="", description="Caller's user ID (X-User-ID).")
    language_code: str = Field(default="", description="The call's language as Sarvam sends it (od = Odia).")
    ffs_context: dict[str, Any] = Field(default_factory=dict, exclude=True,
                                        description="What the model sees of the FFS session on a call.")
    end_interaction: bool = Field(default=False, description="Set by submit_feedback when the call is closing.")
    feedback_prompt_seen: bool = Field(
        default=False, description="True only when the previous assistant turn explicitly asked for feedback.")

    def update_moderation_str(self, moderation_str: str):
        """Update the moderation result of the user's question."""
        self.moderation_str = moderation_str

    def mark_npss_result(
        self,
        raw_result: dict[str, Any],
        source_name: str,
        source_owner: str,
        source_url: str,
    ) -> None:
        """Record successful NPSS usage for deterministic response post-processing."""
        self.npss_used = True
        self.npss_raw_result = raw_result
        self.npss_source_name = source_name
        self.npss_source_owner = source_owner
        self.npss_source_url = source_url

    def _language_string(self):
        """Get the language string for the agrinet agent."""
        if self.lang_code:
            return f"**Selected Language:** {Language.get(self.lang_code).display_name()}"
        else:
            return None
    
    def _query_string(self):
        """Get the query string for the agrinet agent."""
        return "**User:** " + '"' + self.query + '"'

    def _moderation_string(self):
        """Get the moderation string for the agrinet agent."""
        if self.moderation_str:
            return self.moderation_str
        else:
            return None

    def _location_context_string(self):
        """Give the agent explicit access to browser coordinates when available."""
        if self.latitude is not None and self.longitude is not None:
            return (
                "**Browser Location Coordinates:** "
                f"Latitude={self.latitude}, Longitude={self.longitude} "
                "(the device location; never use it, or a place worked out from it, for a crop advisory question: "
                "for crop advice the farmer's state and district come only from the farmer)"
            )
        return None
    
    def _agristack_context_string(self):
        """AgriStack status line read by the prompt's AgriStack rules; absent when not logged in."""
        if self.agristack_status == "consent":
            return (
                "**AgriStack status:** logged in with consent. If this question needs the farmer's place, crop, or "
                "profile details and the farmer did not name/give them, call the AgriStack tool first instead of "
                "asking: `get_agristack_farmer_location` for weather "
                "forecast/advisory/alerts; `get_agristack_farmer_crops` for crop advisory, pests/diseases and mandi "
                "prices; `get_agristack_farmer_profile` for scheme eligibility/application/renewal, grievance "
                "submission, and fertilizer recommendation/quota."
            )
        if self.agristack_status == "no_consent":
            return (
                "**AgriStack status:** logged in without consent. Do not call AgriStack tools. If this question needs "
                "a place or crop the farmer did not name, first say that AgriStack data could not be accessed because "
                "consent is not enabled from their end, then ask for it."
            )
        return None

    def _session_state_string(self):
        """Facts tools saved in earlier turns, so old tool results need not be resent."""
        text = render_state(self.session_state)
        return f"{SESSION_STATE_LABEL} {text}" if text else None

    def get_user_message(self):
        """Get the user message for the agrinet agent."""
        if self.channel == "voice":
            # voice-oan-api: the transcript, plus the FFS workflow snapshot while a booking is in progress
            # (stripped again from saved history, app/voice/history.py).
            message = self._query_string()
            if self.ffs_context:
                message += "\n**FFS workflow:** " + str(self.ffs_context)
            return message
        strings = [
            self._query_string(),
            self._language_string(),
            self._moderation_string(),
            self._location_context_string(),
            self._agristack_context_string(),
            self._session_state_string(),
        ]
        return "\n".join([x for x in strings if x])
