"""POST /v1/assistant/chat/completions: the voice endpoint with the assistant profile.

Same request headers, body and response as POST /v1/chat/completions (app/voice/router.py), which it calls. The
reply comes from Bharati's assistant profile: no hold/recording notices, delay apology, feedback or end of call.
"""
from fastapi import APIRouter, Depends, Header
from fastapi.responses import StreamingResponse

from app.assistant.profile import AssistantStream, assistant_profile, install
from app.voice.auth import get_current_user
from app.voice.models import ChatCompletionRequest
from app.voice.router import chat_completions as voice_chat_completions

install()

router = APIRouter(prefix="/v1/assistant", tags=["assistant"])


@router.post(
    "/chat/completions",
    responses={400: {"description": "Invalid X-Language header"}},
)
async def chat_completions(
    request: ChatCompletionRequest,
    x_tenant_id: str = Header(..., alias="X-Tenant-ID"),
    x_user_id: str = Header(..., alias="X-User-ID"),
    x_session_id: str = Header(..., alias="X-Session-ID"),
    x_language: str = Header(..., alias="X-Language"),
    current_user=Depends(get_current_user),
):
    """Voice chat completions with the assistant profile (headers and body as /v1/chat/completions)."""
    with assistant_profile():
        response = await voice_chat_completions(
            request,
            x_tenant_id=x_tenant_id,
            x_user_id=x_user_id,
            x_session_id=x_session_id,
            x_language=x_language,
            current_user=current_user,
        )
    if isinstance(response, StreamingResponse):  # the body is produced after this handler returns
        response.body_iterator = AssistantStream(response.body_iterator)
    return response
