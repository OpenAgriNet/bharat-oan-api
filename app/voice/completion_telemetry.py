"""Counts every /v1/chat/completions response (OE_ITEM_RESPONSE), including server errors.

Ported from voice-oan-api app/completion_telemetry.py (bh-voice-dev f835915); keep its behaviour until the surfaces are merged."""
import asyncio
import logging
import time
import uuid

from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app.voice.telemetry import post_telemetry_payload

logger = logging.getLogger(__name__)


class CompletionTelemetryMiddleware:
    def __init__(self, app: ASGIApp, path: str):
        self.app = app
        self.path = self._normalize_path(path)

    @staticmethod
    def _normalize_path(path: str) -> str:
        normalized = (path or "/").strip()
        if not normalized.startswith("/"):
            normalized = f"/{normalized}"
        if normalized != "/" and normalized.endswith("/"):
            normalized = normalized.rstrip("/")
        return normalized

    def _matches_completion_path(self, scope: Scope) -> bool:
        request_path = self._normalize_path(scope.get("path") or "/")
        if request_path == self.path:
            return True

        root_path = scope.get("root_path") or ""
        if not root_path:
            return False

        full_path = self._normalize_path(f"{root_path}{scope.get('path') or '/'}")
        return full_path == self.path

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if (
            scope["type"] != "http"
            or scope["method"] != "POST"
            or not self._matches_completion_path(scope)
        ):
            await self.app(scope, receive, send)
            return

        started = time.perf_counter()
        timestamp = int(time.time() * 1000)
        status = 500
        completed = False
        disconnected = False
        error_type = None

        async def track_receive() -> Message:
            nonlocal disconnected
            message = await receive()
            if message["type"] == "http.disconnect":
                disconnected = True
            return message

        async def track_send(message: Message) -> None:
            nonlocal status, completed
            if message["type"] == "http.response.start":
                status = message["status"]
            await send(message)
            if message["type"] == "http.response.body" and not message.get("more_body", False):
                completed = True

        try:
            await self.app(scope, track_receive, track_send)
        except (Exception, asyncio.CancelledError) as exc:
            error_type = (
                "client_disconnect" if isinstance(exc, asyncio.CancelledError)
                else type(exc).__name__
            )
            raise
        finally:
            if completed:
                outcome = "success" if 200 <= status < 300 else "rejected" if 400 <= status < 500 else "error"
                error_type = None if outcome == "success" else f"http_{status}"
            else:
                outcome = "error"
                error_type = "client_disconnect" if disconnected else error_type or "incomplete_response"

            payload = {
                "id": "ekstep.telemetry",
                "ver": "2.2",
                "ets": timestamp,
                "events": [{
                    "eid": "OE_ITEM_RESPONSE",
                    "ver": "2.2",
                    "mid": f"OE_{uuid.uuid4()}",
                    "ets": timestamp,
                    "channel": "BharatVistaar-voice",
                    "pdata": {"id": "BharatVistaar-voice", "ver": "v0.1"},
                    "gdata": {"id": "voice", "ver": "v0.1"},
                    "uid": "voice-service",
                    "did": "voice-service",
                    "sid": "",
                    "edata": {"eks": {
                        "type": "EXT_API_CALL",
                        "target": {
                            "id": "voice_chat_completions",
                            "ver": "v0.1",
                            "type": "NetworkApi",
                            "networkApiDetails": {
                                "apiType": "VOICE_API",
                                "apiService": "voice_chat_completions",
                                "method": "POST",
                                "url": self.path,
                                "statusCode": status,
                                "latencyMs": round((time.perf_counter() - started) * 1000),
                                "success": outcome == "success",
                                "output": {"outcome": outcome, "errorType": error_type},
                            },
                        },
                    }},
                }],
            }
            # Wait after the final response body, not after just the SSE headers.
            try:
                response = await asyncio.shield(
                    asyncio.to_thread(post_telemetry_payload, payload)
                )
                if response is None or not 200 <= response.status_code < 300:
                    logger.warning("Voice completion telemetry delivery failed or is not configured")
            except Exception:
                logger.exception("Voice completion telemetry delivery failed")
