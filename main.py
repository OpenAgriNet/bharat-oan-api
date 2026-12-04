import asyncio
import logging
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from starlette.datastructures import MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send
from app.config import settings
from app.core.cache import cache
from contextlib import asynccontextmanager
from agents.model_registry import get_registry

load_dotenv()

# Set root log level from config so INFO logs (e.g. Bhashini, TTS, Transcribe) appear
_log_level = getattr(logging, (settings.log_level or "INFO").upper(), logging.INFO)
logging.basicConfig(level=_log_level, format=settings.log_format, force=True)

logger = logging.getLogger(__name__)

# Import all routers
# Shared by both surfaces; chat-only routers are imported below, only when chat is served.
from app.routers import health, resolver_callback
# from app.routers import suggestions  # Commented out: suggestion agent disabled

class TimingAllowOriginMiddleware:
    """Add Timing-Allow-Origin to every response.

    Deliberately plain ASGI rather than BaseHTTPMiddleware: BaseHTTPMiddleware runs
    the rest of the app in its own task and cancel scope, which pumps the streaming
    chat response through an extra memory stream and turns a client disconnect into
    cross-task cancellation noise. This only rewrites a response header, so it has no
    reason to sit between the server and the response body.
    """

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        async def send_with_timing_header(message: Message) -> None:
            if message["type"] == "http.response.start":
                # Timing-Allow-Origin accepts "*" or a single origin
                origin = "*" if "*" in settings.allowed_origins or len(settings.allowed_origins) != 1 else settings.allowed_origins[0]
                MutableHeaders(scope=message)["Timing-Allow-Origin"] = origin
            await send(message)

        await self.app(scope, receive, send_with_timing_header)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan events for startup and shutdown"""
    # Startup
    if settings.chat_route_enabled:
        from app.routers import token
        token.validate_multi_provider_auth_config()
    # Only the use cases of the surfaces this process serves, so a chat deployment needs no voice settings
    # (VOICE_PROPORTION_*) and a voice deployment no chat ones (AGRINET_*).
    get_registry().validate(skip=frozenset(
        ({"agrinet", "moderation", "suggestions"} if not settings.chat_route_enabled else set())
        | ({"voice"} if not settings.voice_route_enabled else set())))
    if settings.voice_route_enabled:
        # voice-oan-api: Langfuse ready before the first call; PydanticAI traces through the same provider.
        from contextlib import suppress
        from app.voice.langfuse_client import configure_pydantic_ai_langfuse_tracing, get_langfuse
        get_langfuse()
        with suppress(Exception):
            configure_pydantic_ai_langfuse_tracing()
    print(f"🚀 {settings.app_name} starting up...")
    print(f"📍 Environment: {settings.environment}")
    print(f"🔧 Debug mode: {settings.debug}")
    print(f"🌐 CORS origins: {settings.allowed_origins}")
    if settings.qdrant_url:
        from helpers.scheme_qdrant_search import warm_scheme_search

        logger.info("Pre-warming scheme search embedder...")
        await asyncio.to_thread(warm_scheme_search)
    yield
    # Shutdown
    print(f"🛑 {settings.app_name} shutting down...")
    if settings.voice_route_enabled:
        from app.voice.langfuse_client import safe_flush
        safe_flush()

# Create FastAPI app with settings
app = FastAPI(
    title=settings.app_name,
    debug=settings.debug,
    description="AI-powered Voice Assistant API for Agricultural Support",
    lifespan=lifespan
)

# Add CORS middleware with enhanced settings
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=settings.allowed_credentials,
    allow_methods=settings.allowed_methods,
    allow_headers=settings.allowed_headers,
)

# Add Timing-Allow-Origin middleware for cross-origin timing access
app.add_middleware(TimingAllowOriginMiddleware)


@app.get("/")
async def root():
    """Root endpoint with app information"""
    return {
        "app": settings.app_name,
        "environment": settings.environment,
        "debug": settings.debug,
        "api_prefix": settings.api_prefix
    }

if not (settings.chat_route_enabled or settings.voice_route_enabled):
    raise RuntimeError("Neither CHAT_ROUTE_ENABLED nor VOICE_ROUTE_ENABLED is set: this process would serve nothing")

# Both surfaces: health and the location-resolver callback that the shared tools wait on.
app.include_router(health.router, prefix=settings.api_prefix)
app.include_router(resolver_callback.router, prefix=settings.api_prefix)

if settings.chat_route_enabled:
    from app.routers import callback, chat, file, image, telemetry, token, transcribe, tts  # noqa: E402

    app.include_router(callback.router, prefix=settings.api_prefix)  # AgriStack login callback
    app.include_router(chat.router, prefix=settings.api_prefix)
    app.include_router(transcribe.router, prefix=settings.api_prefix)
    # app.include_router(suggestions.router, prefix=settings.api_prefix)  # Commented out: suggestion agent disabled
    app.include_router(tts.router, prefix=settings.api_prefix)
    app.include_router(file.router, prefix=settings.api_prefix)
    app.include_router(token.router, prefix=settings.api_prefix)
    app.include_router(telemetry.router, prefix=settings.api_prefix)
    app.include_router(image.router, prefix=settings.api_prefix)

if settings.voice_route_enabled:
    # Sarvam voice calls: POST {api_prefix}/v1/chat/completions. Imported only here, so a chat-only
    # deployment never loads the voice agent.
    from app.voice.completion_telemetry import CompletionTelemetryMiddleware  # noqa: E402
    from app.voice.router import router as voice_router  # noqa: E402
    from app.assistant.router import router as assistant_router  # noqa: E402

    app.include_router(voice_router, prefix=settings.api_prefix)
    # Same pipeline, assistant profile (no call behaviour): POST {api_prefix}/v1/assistant/chat/completions.
    app.include_router(assistant_router, prefix=settings.api_prefix)
    # Outermost, so it also counts the 500 responses the server generates for errors.
    app = CompletionTelemetryMiddleware(app, path=f"{settings.api_prefix}{voice_router.prefix}/chat/completions")
