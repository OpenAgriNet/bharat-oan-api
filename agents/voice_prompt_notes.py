"""Voice-only KHC prompt wording; business tools stay shared with chat.

Ported from voice-oan-api agents/voice_prompt_notes.py (bh-voice-dev f835915); keep its behaviour until the surfaces are merged."""
from agents.tools.khc import _turns, _KHC_WORDS, _STATUS_ID_PROMPT, _STATUS_OTP_PROMPT
from helpers.utils import get_prompt

def khc_service_note(messages, current_query: str = "") -> str:
    """Always provide status routing, plus a scoped reminder of an earlier KHC choice.

    Keep explicit KHC choices across follow-up turns without treating them as a permanent
    choice for the whole call. Instructions may run before the current message enters history.
    """
    routing = "\n\n" + get_prompt("voice/grievance_status_routing", context={
        "status_id_prompt": _STATUS_ID_PROMPT,
        "status_otp_prompt": _STATUS_OTP_PROMPT,
    })
    turns = _turns(messages)
    if current_query:
        turns.append(("farmer", current_query))
    for who, text in turns:
        if who == "farmer" and _KHC_WORDS.search(text):
            return routing + (
                "\n\n## Service already chosen (same grievance only)\n"
                "The farmer named Kisan Helpline Center (KHC) in the current request or earlier in this call. "
                "Apply the earlier KHC choice only to that same grievance, if they requested KHC "
                "and have not asked to switch away. A mention in an informational question is not a choice. "
                "For that KHC grievance, for every scheme, including PM-Kisan, PMFBY and AIF, "
                "follow the KHC rules and do not ask which service to use. "
                "Never ask for a PM-Kisan registration number, PMFBY application number or AIF beneficiary ID "
                "for this KHC grievance. Do not combine KHC and scheme-service questions. "
                "For registration: If the scheme is already named, skip the scheme question. Ask only the first missing KHC "
                "detail, reusing everything already supplied; for registration, location comes before the "
                "mobile number and OTP. For status, follow the routing gate above, not the registration steps. "
                "These KHC rules override the general follow-up and source-order "
                "rules: ask one question only. Do not speak source labels while collecting details. "
                "Attribute completed status or registration results naturally to the Kisan Helpline Center."
            )
    return routing
