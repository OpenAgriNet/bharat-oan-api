"""Ekstep telemetry events for voice calls (OE_VOICE_RESPONSE, call feedback).

Ported from voice-oan-api helpers/telemetry.py (bh-voice-dev f835915); keep its behaviour until the surfaces are merged."""
from datetime import datetime
from typing import Dict, List, Optional, Any, Union
from enum import Enum
import os
import uuid
from pydantic import BaseModel, Field, field_validator
import hashlib
import time
import random

import requests
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
)

from helpers.utils import get_logger

logger = get_logger(__name__)

class EventType(str, Enum):
    """Types of telemetry events"""
    OE_START = "OE_START"
    OE_END = "OE_END"
    OE_ITEM_RESPONSE = "OE_ITEM_RESPONSE"
    OE_INTERACT = "OE_INTERACT"
    OE_ASSESS = "OE_ASSESS"
    OE_LEVEL_SET = "OE_LEVEL_SET"
    OE_MEDIA = "OE_MEDIA"
    OE_TRANSLATION = "OE_TRANSLATION"
    OE_MODERATION = "OE_MODERATION"
    OE_VOICE_RESPONSE = "OE_VOICE_RESPONSE"


class PData(BaseModel):
    """Producer data - information about the system that generated the event"""
    id: str
    ver: str
    pid: Optional[str] = None


class GData(BaseModel):
    """Game/content specific data"""
    id: str
    ver: str


class Target(BaseModel):
    """Target information for item response events"""
    id: str
    ver: str
    type: str
    parent: Optional[Dict[str, str]] = None
    questionsDetails: Optional[Dict[str, Any]] = None
    telefeedbackDetails: Optional[Dict[str, Any]] = None


class BaseEventData(BaseModel):
    """Base class for event-specific data"""
    pass


class ItemResponseEks(BaseEventData):
    """Extended data for OE_ITEM_RESPONSE events"""
    target: Target
    qid: str
    type: str
    state: str


class FeedbackEventEks(BaseEventData):
    """Extended data for OE_ITEM_RESPONSE feedback events (eid=OE_ITEM_RESPONSE, target.type=TeleFeedback)"""
    target: Target


class EndEventEks(BaseEventData):
    """Extended data for OE_END events"""
    progress: int
    stageid: str = ""
    length: float


class StartEventEks(BaseEventData):
    """Extended data for OE_START events"""
    pass


class MediaEventEks(BaseEventData):
    """Extended data for OE_MEDIA events"""
    type: str
    media_type: str
    media_id: str
    session_id: str
    storage: Dict[str, str]
    duration: Optional[float] = None


class TranslationEventEks(BaseEventData):
    """Extended data for OE_TRANSLATION events"""
    target: Target
    type: str

class QueryTranslationEventEks(BaseEventData):
    """Extended data for OE_QUERY_TRANSLATION events"""
    target: Target
    type: str


class ModerationEventEks(BaseEventData):
    """Extended data for OE_MODERATION events"""
    target: Target
    type: str
    # content_id: str
    # session_id: str
    # content_type: str
    # moderation_service: str
    # flagged: bool
    # action_taken: Optional[str] = None
    # reason: Optional[str] = None


class VoiceResponseEventEks(BaseEventData):
    """Extended data for OE_VOICE_RESPONSE (per voice user turn / question)."""

    target: Target
    qid: str


class EData(BaseModel):
    """Event specific data"""
    eks: Union[Dict[str, Any], BaseEventData]


class TelemetryEvent(BaseModel):
    """Individual telemetry event"""
    eid: EventType
    ver: str = "2.2"
    mid: str = ""
    ets: int = Field(default_factory=lambda: int(datetime.now().timestamp() * 1000))
    channel: str
    pdata: PData
    gdata: GData
    cdata: List[Dict[str, Any]] = Field(default_factory=list)
    uid: str
    sid: str = ""
    did: str
    edata: EData
    etags: Dict[str, List[Any]] = Field(default_factory=lambda: {"partner": []})
    
    @field_validator("mid", mode="before")
    def generate_mid_if_empty(cls, values):
        if not values.get("mid"):
            random_str = f"{time.time()}{random.random()}"
            values["mid"] = f"OE_{hashlib.md5(random_str.encode()).hexdigest()}"
        return values


class TelemetryRequest(BaseModel):
    """Telemetry API request payload"""
    id: str = "ekstep.telemetry"
    ver: str = "2.2"
    ets: int = Field(default_factory=lambda: int(datetime.now().timestamp() * 1000))
    events: List[TelemetryEvent]


class TelemetryServerError(Exception):
    """Raised when telemetry API returns 500 or 429 so callers can retry."""

    def __init__(self, response: requests.Response):
        self.response = response
        super().__init__(f"Telemetry API returned {response.status_code}: {response.text[:200]}")


TELEMETRY_HEADERS = {
    "Accept": "*/*",
    "Content-Type": "application/json",
    "X-Requested-With": "XMLHttpRequest",
    "dataType": "json",
}


def post_telemetry_payload(payload: Dict[str, Any]) -> Optional[requests.Response]:
    """
    POST payload to TELEMETRY_API_URL with retries (transient errors and 5xx/429).
    Returns the response on success, or None if all retries failed or URL is unset.
    """
    url = os.getenv("TELEMETRY_API_URL")
    if not url:
        logger.warning("TELEMETRY_API_URL not set, skipping telemetry")
        return None

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        retry=retry_if_exception_type((requests.RequestException, TelemetryServerError)),
        reraise=True,
    )
    def _post() -> requests.Response:
        resp = requests.post(
            url,
            headers=TELEMETRY_HEADERS,
            json=payload,
            timeout=(30, 60),
        )
        if resp.status_code == 429 or 500 <= resp.status_code:
            raise TelemetryServerError(resp)
        return resp

    try:
        return _post()
    except (requests.RequestException, TelemetryServerError) as e:
        logger.exception("Telemetry POST failed after retries: %s", e)
        return None




def create_event(
    event_type: EventType,
    event_data: Union[Dict[str, Any], BaseEventData],
    uid: str,
    channel: str = "Bharat Vistaar Voice AI",
    did: str = "default-email",
    sid: str = "",
    pdata_id: str = "Bharat Vistaar Voice AI",
    pdata_ver: str = "v0.1",
    gdata_id: str = "content_id",
    gdata_ver: str = "content_ver",
    timestamp: Optional[int] = None,
) -> TelemetryEvent:
    """
    Generic event creator function
    
    Args:
        event_type: Type of event
        event_data: Event-specific data
        uid: User ID
        channel: Channel name
        did: Device ID
        sid: Session ID
        pdata_id: Producer data ID
        pdata_ver: Producer data version
        gdata_id: Game/content data ID
        gdata_ver: Game/content data version
        timestamp: Event timestamp in milliseconds
        
    Returns:
        TelemetryEvent: A telemetry event
    """
    event = TelemetryEvent(
        eid=event_type,
        ets=timestamp if timestamp is not None else int(datetime.now().timestamp() * 1000),
        channel=channel,
        pdata=PData(id=pdata_id, ver=pdata_ver),
        gdata=GData(id=gdata_id, ver=gdata_ver),
        uid=uid,
        sid=sid,
        did=did,
        edata=EData(eks=event_data)
    )
    # Keep eid as EventType so Pydantic serializes it correctly (str Enum → string in JSON)
    event.edata.eks = event.edata.eks.model_dump()
    return event


def create_start_event(
    uid: str,
    channel: str = "Bharat Vistaar Voice AI",
    did: str = "default-email",
    pdata_id: str = "Bharat Vistaar Voice AI",
    pdata_ver: str = "v0.1",
    gdata_id: str = "content_id",
    gdata_ver: str = "content_ver",
    timestamp: Optional[int] = None,
) -> TelemetryEvent:
    """Creates a start event for telemetry"""
    return create_event(
        event_type=EventType.OE_START,
        event_data=StartEventEks(),
        uid=uid,
        channel=channel,
        did=did,
        pdata_id=pdata_id,
        pdata_ver=pdata_ver,
        gdata_id=gdata_id,
        gdata_ver=gdata_ver,
        timestamp=timestamp
    )

def create_item_response_event(
    uid: str,
    qid: str,
    question_text: str,
    session_id: str,
    type: str = "CHOOSE",
    channel: str = "Bharat Vistaar Voice AI",
    did: str = "default-email",
    pdata_id: str = "Bharat Vistaar Voice AI",
    pdata_ver: str = "v0.1",
    gdata_id: str = "content_id",
    gdata_ver: str = "content_ver",
    timestamp: Optional[int] = None,
) -> TelemetryEvent:
    """Creates an item response event for telemetry"""
    target = Target(
        id="default",
        ver="v0.1",
        type="Question",
        parent={"id": "p1", "type": "default"},
        questionsDetails={
            "questionText": question_text,
            "sessionId": session_id
        }
    )
    
    return create_event(
        event_type=EventType.OE_ITEM_RESPONSE,
        event_data=ItemResponseEks(
            target=target,
            qid=qid,
            type=type,
            state=""
        ),
        uid=uid,
        sid=session_id,
        channel=channel,
        did=did,
        pdata_id=pdata_id,
        pdata_ver=pdata_ver,
        gdata_id=gdata_id,
        gdata_ver=gdata_ver,
        timestamp=timestamp
    )


def generate_voice_question_id() -> str:
    """Return a new UUID string for voice question / turn correlation (qid)."""
    return str(uuid.uuid4())


def create_voice_response_event(
    uid: str,
    session_id: str,
    question_text: Optional[str] = None,
    qid: Optional[str] = None,
    source_lang: str = "",
    target_lang: str = "",
    response_text: Optional[str] = None,
    channel: Optional[str] = None,
    did: str = "default-email",
    pdata_id: str = "BharatVistaar-voice",
    pdata_ver: str = "v0.1",
    gdata_id: str = "content_id",
    gdata_ver: str = "content_ver",
    timestamp: Optional[int] = None,
) -> TelemetryEvent:
    """
    OE_VOICE_RESPONSE: one event per voice turn (user question + optional agent response).
    qid is generated when omitted. Session id is on the event sid; optional questionText and
    responseText live under target.questionsDetails (questionText omitted when question_text is None).
    """
    if qid is None:
        qid = generate_voice_question_id()
    if channel is None:
        channel = os.getenv("TELEMETRY_CHANNEL") or "Bharat Vistaar Voice AI"

    details: Dict[str, Any] = {}
    if question_text is not None:
        details["questionText"] = question_text
    if response_text is not None:
        details["responseText"] = response_text
    if source_lang:
        details["sourceLang"] = source_lang
    if target_lang:
        details["targetLang"] = target_lang

    target = Target(
        id="default",
        ver="v0.1",
        type="VoiceQuestion",
        parent={"id": "p1", "type": "default"},
        questionsDetails=details,
    )
    return create_event(
        event_type=EventType.OE_VOICE_RESPONSE,
        event_data=VoiceResponseEventEks(target=target, qid=qid),
        uid=uid,
        sid=session_id,
        channel=channel,
        did=did,
        pdata_id=pdata_id,
        pdata_ver=pdata_ver,
        gdata_id=gdata_id,
        gdata_ver=gdata_ver,
        timestamp=timestamp,
    )


def create_feedback_event(
    session_id: str,
    feedback_type: str,
    feedback_text: str,
    uid: str,
    channel: Optional[str] = None,
    did: str = "DEFAULT-USER",
    pdata_id: str = "BharatVistaar",
    pdata_ver: str = "v0.1",
    gdata_id: str = "content_id",
    gdata_ver: str = "content_ver",
    timestamp: Optional[int] = None,
) -> TelemetryEvent:
    """
    Creates an OE_ITEM_RESPONSE telemetry event for feedback (Ekstep format).
    feedback_type should be "like" or "dislike".
    uid should be the user id passed from feedback (or context).
    channel is read from TELEMETRY_CHANNEL env if not passed.
    """
    if channel is None:
        channel = os.getenv(
            "TELEMETRY_CHANNEL"
        )
    target = Target(
        id="default",
        ver="v0.1",
        type="TeleFeedback",
        parent={"id": "p1", "type": "default"},
        telefeedbackDetails={
            "feedbackText": feedback_text or "",
            "sessionId": session_id,
            "feedbackType": feedback_type,
        },
    )
    return create_event(
        event_type=EventType.OE_ITEM_RESPONSE,
        event_data=FeedbackEventEks(target=target),
        uid=uid,
        sid=session_id,
        channel=channel,
        did=did,
        pdata_id=pdata_id,
        pdata_ver=pdata_ver,
        gdata_id=gdata_id,
        gdata_ver=gdata_ver,
        timestamp=timestamp,
    )


def create_end_event(
    uid: str,
    progress: int,
    length: float,
    session_id: str = "",
    channel: str = "Bharat Vistaar Voice AI",
    did: str = "default-email",
    pdata_id: str = "Bharat Vistaar Voice AI",
    pdata_ver: str = "v0.1",
    gdata_id: str = "content_id",
    gdata_ver: str = "content_ver",
    timestamp: Optional[int] = None,
) -> TelemetryEvent:
    """Creates an end event for telemetry"""
    return create_event(
        event_type=EventType.OE_END,
        event_data=EndEventEks(
            progress=progress,
            stageid="",
            length=length
        ),
        uid=uid,
        sid=session_id,
        channel=channel,
        did=did,
        pdata_id=pdata_id,
        pdata_ver=pdata_ver,
        gdata_id=gdata_id,
        gdata_ver=gdata_ver,
        timestamp=timestamp
    )


def create_audio_upload_event(
    session_id: str,
    bucket_name: str,
    file_key: str,
    uid: str = "system",
    channel: str = "Bharat Vistaar Voice AI",
    did: str = "system",
    pdata_id: str = "Bharat Vistaar Voice AI",
    pdata_ver: str = "v0.1",
    gdata_id: str = "content_id",
    gdata_ver: str = "content_ver",
    timestamp: Optional[int] = None,
) -> TelemetryEvent:
    """Creates an audio upload event for telemetry"""
    return create_event(
        event_type=EventType.OE_MEDIA,
        event_data=MediaEventEks(
            type="AUDIO_UPLOAD",
            media_type="audio",
            media_id=file_key,
            session_id=session_id,
            storage={
                "bucket": bucket_name,
                "key": file_key
            }
        ),
        uid=uid,
        sid=session_id,
        channel=channel,
        did=did,
        pdata_id=pdata_id,
        pdata_ver=pdata_ver,
        gdata_id=gdata_id,
        gdata_ver=gdata_ver,
        timestamp=timestamp
    )


def create_translation_event(
    source_language: str,
    target_language: str,
    content_id: str,
    session_id: str,
    content_type: str,
    translation_service: str,
    success: bool = True,
    uid: str = "system",
    channel: str = "Bharat Vistaar Voice AI",
    did: str = "system",
    pdata_id: str = "Bharat Vistaar Voice AI",
    pdata_ver: str = "v0.1",
    gdata_id: str = "content_id",
    gdata_ver: str = "content_ver",
    timestamp: Optional[int] = None,
    translated_text: str = None,
    original_text: str = None,
    chars_count: int = None,
) -> TelemetryEvent:
    """Creates a translation event for telemetry"""
    target = Target(
        id="default",
        ver="v0.1",
        type="Translation",
        parent={"id": "p1", "type": "default"},
        questionsDetails={
            "sourceLanguage": source_language,
            "targetLanguage": target_language,
            "contentId": content_id,
            "sessionId": session_id,
            "contentType": content_type,
            "translationService": translation_service,
            "translatedText": translated_text,
            "success": success,
            "originalText": original_text,
            "charsCount": chars_count
        }
    )
    return create_event(
        event_type=EventType.OE_TRANSLATION,
        event_data=TranslationEventEks(
            target=target,
            type="TEXT_TRANSLATION"
        ),
        uid=uid,
        sid=session_id,
        channel=channel,
        did=did,
        pdata_id=pdata_id,
        pdata_ver=pdata_ver,
        gdata_id=gdata_id,
        gdata_ver=gdata_ver,
        timestamp=timestamp
    )

def create_moderation_event(
    question_text: str,
    moderation_type: str,
    content_id: str,
    session_id: str,
    content_type: str,
    moderation_service: str,
    flagged: bool,
    category: Optional[str] = None,
    action: Optional[str] = None,
    uid: str = "system",
    channel: str = "Bharat Vistaar Voice AI",
    did: str = "system",
    pdata_id: str = "Bharat Vistaar Voice AI",
    pdata_ver: str = "v0.1",
    gdata_id: str = "content_id",
    gdata_ver: str = "content_ver",
    timestamp: Optional[int] = None,
) -> TelemetryEvent:
    """Creates a moderation event for telemetry"""
    target = Target(
        id="default",
        ver="v0.1",
        type="Question",
        parent={"id": "p1", "type": "default"},
        questionsDetails={
            "questionText": question_text,
            "sessionId": session_id,
            "contentId": content_id,
            "contentType": content_type,
            "moderationService": moderation_service,
            "flagged": flagged,
            "category": category,
            "action": action
        }
    )
    return create_event(
        event_type=EventType.OE_MODERATION,
        event_data=ModerationEventEks(
            target=target,
            type=moderation_type
            # content_id=content_id,
            # session_id=session_id,
            # content_type=content_type,
            # moderation_service=moderation_service,
            # flagged=flagged,
            # action_taken=action_taken,
            # reason=reason
        ),
        uid=uid,
        sid=session_id,
        channel=channel,
        did=did,
        pdata_id=pdata_id,
        pdata_ver=pdata_ver,
        gdata_id=gdata_id,
        gdata_ver=gdata_ver,
        timestamp=timestamp
    )

# TODO: Directly call the task isntead of this
# def log_audio_upload(
#     session_id: str,
#     bucket_name: str,
#     file_key: str,
#     token: str = "",
#     uid: str = "system",
#     timestamp: Optional[int] = None
# ) -> Dict:
#     """Logs an audio upload to telemetry"""
    
#     return send_telemetry.s(request=telemetry_request.model_dump()).apply_async()


