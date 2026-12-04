"""POST /v1/chat/completions for Sarvam voice calls.

Ported from voice-oan-api app/routers/openai.py (bh-voice-dev f835915); keep its behaviour until the surfaces are merged."""
from fastapi import APIRouter, Header, HTTPException, Depends
from fastapi.responses import StreamingResponse
from app.voice.models import ChatCompletionRequest
from app.voice.completions import generate_openai_stream, generate_openai_response
from app.voice.auth import get_current_user
from app.voice.languages import parse_iso_language_header
from app.services.session_state import load_state
from agents.assistant import CALL_TYPES
from agents.voice import VOICE_AGENT
from helpers.utils import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/v1", tags=["openai"])

@router.post(
    "/chat/completions",
    responses={400: {"description": "Invalid X-Language or X-Call-Type header"}},
)
async def chat_completions(
    request: ChatCompletionRequest,
    x_tenant_id: str = Header(..., alias="X-Tenant-ID"),
    x_user_id: str = Header(..., alias="X-User-ID"),
    x_session_id: str = Header(..., alias="X-Session-ID"),
    x_language: str = Header(..., alias="X-Language"),
    x_call_type: str | None = Header(None, alias="X-Call-Type"),
    current_user=Depends(get_current_user),
):
    """
    OpenAI-compatible chat completions endpoint with streaming support.
    
    This endpoint accepts messages in the standard OpenAI API format and returns
    responses compatible with OpenAI's chat completion API. Supports both streaming
    and non-streaming responses.
    
    Headers:
    - X-Tenant-ID: Tenant identifier (required)
    - X-User-ID: User identifier (required)
    - X-Session-ID: Session identifier (required)
    - X-Language: Sarvam-detected language code (required)
    - X-Call-Type: voice (default) or assistant (optional). assistant uses the assistant profile: Bharati's
      skills without call behaviour (no notices, feedback or end of call).

    X-Language is the authoritative language-detection result. Supported values
    are: en, hi, od, pa, ta, te, kn, ml, gu, mr, bn.
    """
    # Use header values directly
    user_id = x_user_id
    tenant_id = x_tenant_id
    session_id = x_session_id
    try:
        language_code = parse_iso_language_header(x_language)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    agent = (x_call_type or VOICE_AGENT).strip().lower()
    if agent not in CALL_TYPES:
        raise HTTPException(status_code=400, detail=f"X-Call-Type must be one of: {', '.join(CALL_TYPES)}")

    logger.info(
        f"Voice API chat completions request - session_id: {session_id}, "
        f"language: {x_language.strip().lower()}, stream: {request.stream}, "
        f"model: {request.model}"
    )

    if not request.messages:
        logger.error(f"Voice API missing messages field, session_id: {session_id}", stack_info=True)
        raise HTTPException(status_code=400, detail="messages field is required")

    user_messages = [msg for msg in request.messages if msg.role == "user"]
    if not user_messages:
        logger.error(f"Voice API no user message in request, session_id: {session_id}", stack_info=True)
        raise HTTPException(status_code=400, detail="At least one user message is required")

    # Facts the shared tools saved in earlier turns of this call (FFS workflow, places...), in one Redis read.
    session_state = await load_state(session_id)
    # Sarvam supplies the latest transcript; prior turns come from our history.
    request = request.model_copy(update={"messages": [user_messages[-1]]})

    if request.stream:
        logger.info(f"Voice API starting streaming response, session_id: {session_id}")
        try:
            return StreamingResponse(
                generate_openai_stream(
                    request=request,
                    session_id=session_id,
                    user_id=user_id,
                    language_code=language_code,
                    session_state=session_state,
                    agent=agent,
                ),
                media_type="text/event-stream",
                headers={
                    "Cache-Control": "no-cache",
                    "Connection": "keep-alive",
                }
            )
        except Exception as e:
            logger.error(
                f"Voice API streaming error, session_id: {session_id}, error: {e!r}",
                exc_info=True,
            )
            raise
    else:
        logger.info(f"Voice API starting non-streaming response, session_id: {session_id}")
        try:
            response = await generate_openai_response(
                request=request,
                session_id=session_id,
                user_id=user_id,
                tenant_id=tenant_id,
                language_code=language_code,
                session_state=session_state,
                agent=agent,
            )
            logger.info(f"Voice API non-streaming response ready, session_id: {session_id}")
            return response
        except Exception as e:
            logger.error(
                f"Voice API non-streaming error, session_id: {session_id}, error: {e!r}",
                exc_info=True,
            )
            raise

@router.get("/")
async def openai_root():
    """Root endpoint for OpenAI-compatible API"""
    return {
        "message": "OpenAI-compatible API server",
        "endpoint": "/v1/chat/completions",
        "version": "1.0"
    }
