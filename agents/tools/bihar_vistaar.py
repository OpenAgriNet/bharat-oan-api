"""BH -> BiharVistaar cross-network scheme search and scheme application status (OTP)."""

from __future__ import annotations

import json
import os
import re
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List

import httpx
from langfuse import observe
from pydantic import BaseModel, Field
from pydantic_ai import ModelRetry
from pydantic_ai.tools import RunContext

from agents.deps import FarmerContext
from agents.tools.pmkisan_scheme_status import generate_transaction_id
from app.config import DEFAULT_HTTP_TIMEOUT
from app.services.session_state import register_section, remember
from helpers.langfuse_tracing import lf_update_current_observation
from helpers.utils import get_logger, to_ascii_digits

logger = get_logger(__name__)

DEFAULT_SCHEME_DOMAIN = "bihar-scheme:oan"
DEFAULT_SEARCH_TTL = "PT30S"
# init/status are addressed to one BPP (search is broadcast), so the BAP client needs these.
DEFAULT_BPP_ID = "bpp-network-bihar"
DEFAULT_BPP_URI = "https://bv-adapter.biharkrishi.in/bpp/receiver"


def _scheme_domain() -> str:
    return (os.getenv("BIHAR_SCHEME_DOMAIN") or DEFAULT_SCHEME_DOMAIN).strip() or DEFAULT_SCHEME_DOMAIN


def _bap_search_url() -> str:
    endpoint = (os.getenv("BAP_ENDPOINT") or "").strip().rstrip("/")
    if not endpoint:
        raise ValueError("BAP_ENDPOINT is not configured")
    if endpoint.endswith("/search"):
        return endpoint
    return f"{endpoint}/search"


def _iso_timestamp() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def build_scheme_search_payload(query: str) -> Dict[str, Any]:
    return {
        "context": {
            "domain": _scheme_domain(),
            "action": "search",
            "version": "1.1.0",
            "bap_id": os.getenv("BAP_ID"),
            "bap_uri": os.getenv("BAP_URI"),
            "transaction_id": str(uuid.uuid4()),
            "message_id": str(uuid.uuid4()),
            "timestamp": _iso_timestamp(),
            "ttl": os.getenv("BIHAR_SEARCH_TTL", DEFAULT_SEARCH_TTL),
        },
        "message": {"intent": {"descriptor": {"name": (query or "").strip()}}},
    }


class BiharCrossNetworkSchemeResponse(BaseModel):
    responses: list = Field(default_factory=list)

    def _items(self) -> List[Dict[str, Any]]:
        items: List[Dict[str, Any]] = []
        for block in self.responses:
            if not isinstance(block, dict):
                continue
            catalog = (block.get("message") or {}).get("catalog") or {}
            for provider in catalog.get("providers") or []:
                items.extend(provider.get("items") or [])
        return items

    def __str__(self) -> str:
        items = self._items()
        if not items:
            return "No scheme data found for this scheme."

        parts: List[str] = ["**Source:** Government Scheme Information", ""]
        for item in items:
            descriptor = item.get("descriptor") or {}
            parts.append(f"## {(descriptor.get('name') or item.get('id') or 'Scheme').strip()}")
            short_desc = (descriptor.get("short_desc") or "").strip()
            if short_desc:
                parts.append(short_desc)
            for tag in item.get("tags") or []:
                name = (tag.get("name") or "").strip()
                value = str(tag.get("value") or "").strip()
                if name and value and value.lower() != "null" and tag.get("display", True):
                    parts.append(f"- {name}: {value}")
            parts.append("")
        return "\n".join(parts).strip()


@observe(name="tool:call_bihar_vistaar_network", as_type="tool")
async def call_bihar_vistaar_network(
    ctx: RunContext[FarmerContext],
    query: str,
) -> str:
    """Fetch Bihar Krishi scheme info via network search.

    Use for Bihar state agriculture scheme queries (seed subsidy, farm machinery,
    irrigation, etc.) available over the Bihar cross-network catalog. Do not use
    for national schemes handled by search_schemes.

    Args:
        query: Short free-text scheme query, e.g. "seed subsidy".
    """
    query = (query or "").strip()
    if not query:
        raise ModelRetry("query is required for Bihar scheme search. Example: query='seed subsidy'.")

    payload = build_scheme_search_payload(query)
    payload["context"]["tags"] = {
        "session_id": ctx.deps.session_id or "",
        "question_id": ctx.deps.question_id or "",
    }

    lf_update_current_observation(
        input={"query": query},
        metadata={
            "tool": "call_bihar_vistaar_network",
            "cross_network": "bihar_vistaar",
            "query": query,
            "domain": payload["context"]["domain"],
            "transaction_id": payload["context"]["transaction_id"],
        },
    )

    try:
        url = _bap_search_url()
        logger.info(
            "Beckn [call_bihar_vistaar_network/search] URL: %s domain=%s",
            url,
            payload["context"]["domain"],
        )
        logger.info(
            "Beckn [call_bihar_vistaar_network/search] payload: %s",
            json.dumps(payload, ensure_ascii=False),
        )

        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=payload, timeout=DEFAULT_HTTP_TIMEOUT)

        logger.info("Beckn [call_bihar_vistaar_network/search] status: %s", response.status_code)

        if response.status_code != 200:
            logger.error(
                "BiharVistaar network search returned %s: %s",
                response.status_code,
                (response.text or "")[:500],
            )
            lf_update_current_observation(
                metadata={
                    "tool": "call_bihar_vistaar_network",
                    "http_status": int(response.status_code),
                }
            )
            return "Scheme information is temporarily unavailable. Please try again later."

        try:
            data = response.json()
        except json.JSONDecodeError:
            return (response.text or "").strip() or "BiharVistaar network returned a non-JSON response."

        responses = data.get("responses", data if isinstance(data, list) else [])
        if not isinstance(responses, list):
            responses = []

        result = str(BiharCrossNetworkSchemeResponse.model_validate({"responses": responses}))
        lf_update_current_observation(
            metadata={
                "tool": "call_bihar_vistaar_network",
                "has_scheme_data": "No scheme data found" not in result,
            }
        )
        return result

    except ValueError as e:
        logger.error("BiharVistaar cross-network config error: %s", e)
        return "BiharVistaar cross-network is not configured. Set BAP_ENDPOINT, BAP_ID, and BAP_URI."
    except httpx.TimeoutException:
        logger.error("BiharVistaar network request timed out")
        return "BiharVistaar request timed out. Please try again later."
    except httpx.RequestError as e:
        logger.error("BiharVistaar network request failed: %s", e)
        return f"BiharVistaar request failed: {e!s}"
    except Exception as e:
        logger.error("Unexpected BiharVistaar network error: %s", e)
        raise ModelRetry(f"Unexpected error calling BiharVistaar network. {e!s}") from e

# ---------------------------------------------------------------------------
# Scheme application status: init (sends an OTP) -> status (checks the OTP).
# Both calls must share one transaction_id, derived from the session and the
# application number so the second call needs no stored state.
# ---------------------------------------------------------------------------

SESSION_SECTION = register_section("bihar_scheme")

STATUS_UNAVAILABLE = "Bihar scheme status service is temporarily unavailable. Please try again later."
_APPLICATION_RE = re.compile(r"[A-Z0-9/-]{4,40}")
_OTP_RE = re.compile(r"\d{4,8}")


class _BiharStatusUnavailable(Exception):
    pass


def _bap_url(action: str) -> str:
    endpoint = (os.getenv("BAP_ENDPOINT") or "").strip().rstrip("/")
    if not endpoint:
        raise ValueError("BAP_ENDPOINT is not configured")
    for suffix in ("/search", "/init", "/status"):
        if endpoint.endswith(suffix):
            endpoint = endpoint[: -len(suffix)]
            break
    return f"{endpoint}/{action}"


def normalize_application_number(value: str) -> str:
    return to_ascii_digits(value or "").strip().upper().replace(" ", "")


def status_transaction_id(session_id: str, application_number: str) -> str:
    return generate_transaction_id(session_id or "", f"bihar-scheme:{application_number}")


def _context(action: str, transaction_id: str, ctx: RunContext[FarmerContext]) -> Dict[str, Any]:
    return {
        "domain": _scheme_domain(),
        "action": action,
        "version": "1.1.0",
        "bap_id": os.getenv("BAP_ID"),
        "bap_uri": os.getenv("BAP_URI"),
        "bpp_id": (os.getenv("BIHAR_BPP_ID") or "").strip() or DEFAULT_BPP_ID,
        "bpp_uri": (os.getenv("BIHAR_BPP_URI") or "").strip() or DEFAULT_BPP_URI,
        "transaction_id": transaction_id,
        "message_id": str(uuid.uuid4()),
        "timestamp": _iso_timestamp(),
        "ttl": os.getenv("BIHAR_SEARCH_TTL", DEFAULT_SEARCH_TTL),
        "tags": {
            "session_id": ctx.deps.session_id or "",
            "question_id": ctx.deps.question_id or "",
        },
    }


def build_status_init_payload(
    ctx: RunContext[FarmerContext], transaction_id: str, application_number: str
) -> Dict[str, Any]:
    return {
        "context": _context("init", transaction_id, ctx),
        "message": {
            "order": {
                "fulfillments": [
                    {
                        "customer": {
                            "person": {
                                "tags": [
                                    {
                                        "descriptor": {"code": "reg-details"},
                                        "list": [
                                            {"descriptor": {"code": "reg-number"}, "value": application_number}
                                        ],
                                    }
                                ]
                            }
                        }
                    }
                ]
            }
        },
    }


def build_status_payload(ctx: RunContext[FarmerContext], transaction_id: str, otp: str) -> Dict[str, Any]:
    # The provider reads the OTP from message.order_id.
    return {"context": _context("status", transaction_id, ctx), "message": {"order_id": otp}}


def _loggable(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Payload with the OTP masked, for logs."""
    message = payload.get("message") or {}
    if "order_id" in message:
        return {**payload, "message": {**message, "order_id": "******"}}
    return payload


def _envelopes(data: Any) -> List[Dict[str, Any]]:
    """The BAP returns {"responses": [...]}; accept a bare list or a single envelope too."""
    if isinstance(data, dict):
        blocks = data["responses"] if "responses" in data else [data]
    elif isinstance(data, list):
        blocks = data
    else:
        blocks = []
    return [b for b in blocks if isinstance(b, dict)]


async def _post(action: str, payload: Dict[str, Any]) -> List[Dict[str, Any]]:
    url = _bap_url(action)
    logger.info("Beckn [bihar_scheme_status/%s] URL: %s", action, url)
    logger.info("Beckn [bihar_scheme_status/%s] payload: %s", action, json.dumps(_loggable(payload), ensure_ascii=False))
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=payload, timeout=DEFAULT_HTTP_TIMEOUT)
    except httpx.TimeoutException as e:
        logger.error("Bihar scheme status %s timed out", action)
        raise _BiharStatusUnavailable("Bihar scheme status request timed out. Please try again later.") from e
    except httpx.RequestError as e:
        logger.error("Bihar scheme status %s request failed: %s", action, e)
        raise _BiharStatusUnavailable(STATUS_UNAVAILABLE) from e

    logger.info("Beckn [bihar_scheme_status/%s] status: %s", action, response.status_code)
    logger.info("Beckn [bihar_scheme_status/%s] response: %s", action, (response.text or "")[:2000])
    if not 200 <= response.status_code < 300:
        logger.error("Bihar scheme status %s returned %s", action, response.status_code)
        raise _BiharStatusUnavailable(STATUS_UNAVAILABLE)
    try:
        return _envelopes(response.json())
    except json.JSONDecodeError as e:
        logger.error("Bihar scheme status %s returned non-JSON", action)
        raise _BiharStatusUnavailable(STATUS_UNAVAILABLE) from e


def _first_error(envelopes: List[Dict[str, Any]]) -> Dict[str, Any] | None:
    for block in envelopes:
        error = block.get("error")
        if isinstance(error, dict) and (error.get("code") or error.get("message")):
            return error
    return None


def _error_text(error: Dict[str, Any]) -> str:
    code = str(error.get("code") or "").strip()
    message = str(error.get("message") or "").strip() or "The request could not be completed."
    return f"Error ({code}): {message}" if code else f"Error: {message}"


def _orders(envelopes: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    orders = []
    for block in envelopes:
        order = (block.get("message") or {}).get("order")
        if isinstance(order, dict):
            orders.append(order)
    return orders


def format_init_response(envelopes: List[Dict[str, Any]]) -> tuple[bool, str]:
    """(otp_sent, text for the model)."""
    error = _first_error(envelopes)
    if error:
        return False, _error_text(error)
    notes = []
    for order in _orders(envelopes):
        for item in order.get("items") or []:
            for tag in item.get("tags") or []:
                descriptor = tag.get("descriptor") or {}
                text = (descriptor.get("short_desc") or descriptor.get("name") or "").strip()
                if text:
                    notes.append(text)
    if not notes:
        return False, "No response from the Bihar scheme service for this application number. Please try again later."
    return True, "\n".join(dict.fromkeys(notes))


def _tag_fields(tag: Dict[str, Any]) -> Dict[str, str]:
    fields = {}
    for entry in tag.get("list") or []:
        code = ((entry.get("descriptor") or {}).get("code") or "").strip()
        if code:
            fields[code] = str(entry.get("value") or "").strip()
    return fields


def format_status_response(envelopes: List[Dict[str, Any]]) -> tuple[Dict[str, Any] | None, str]:
    """(session summary or None if no status came back, text for the model)."""
    error = _first_error(envelopes)
    if error:
        return None, _error_text(error)
    orders = _orders(envelopes)
    if not orders:
        return None, "No status was returned for this application. Please try again later."

    parts: List[str] = ["**Source: Bihar Krishi — Schemes**", ""]
    applications: List[Dict[str, str]] = []
    for order in orders:
        provider = ((order.get("provider") or {}).get("descriptor") or {}).get("name")
        if order.get("id"):
            parts.append(f"Application number: {order['id']}")
        if provider:
            parts.append(f"Department: {provider}")
        if order.get("status"):
            parts.append(f"Order status: {order['status']}")
        schemes = {
            fid: ((item.get("descriptor") or {}).get("name") or item.get("id") or "").strip()
            for item in order.get("items") or []
            for fid in item.get("fulfillment_ids") or []
        }
        for fulfillment in order.get("fulfillments") or []:
            fid = fulfillment.get("id") or ""
            state = (fulfillment.get("state") or {}).get("descriptor") or {}
            state_name = (state.get("name") or state.get("code") or "").strip()
            parts.append("")
            heading = f"## Application {fid}" if fid else "## Application"
            if schemes.get(fid):
                heading += f" (scheme {schemes[fid]})"
            parts.append(heading)
            if state_name:
                detail = (state.get("long_desc") or state.get("short_desc") or "").strip()
                parts.append(f"Current status: {state_name}" + (f" — {detail}" if detail else ""))
            steps = []
            for tag in fulfillment.get("tags") or []:
                code = ((tag.get("descriptor") or {}).get("code") or "")
                if not code.startswith("status_step"):
                    continue
                fields = _tag_fields(tag)
                name = fields.get("name") or (tag.get("descriptor") or {}).get("name") or code
                steps.append((fields.get("step") or "", name, fields.get("status") or "PENDING"))
            if steps:
                steps.sort(key=lambda s: int(s[0]) if s[0].isdigit() else 999)
                parts.append("Approval steps:")
                parts.extend(f"{i}. {name}: {status}" for i, (_, name, status) in enumerate(steps, 1))
            applications.append({k: v for k, v in {
                "application_id": fid, "scheme": schemes.get(fid), "status": state_name}.items() if v})
    summary = {"status_summary": applications} if applications else {"status_summary": [{"status": orders[0].get("status") or ""}]}
    return summary, "\n".join(parts).strip()


@observe(name="tool:initiate_bihar_scheme_status_check", as_type="tool")
async def initiate_bihar_scheme_status_check(ctx: RunContext[FarmerContext], application_number: str) -> str:
    """Start a Bihar Krishi scheme application status check: sends an OTP to the mobile registered with the application.

    Use when the farmer wants the status of their OWN Bihar state agriculture scheme application
    (DBT Agriculture / Bihar Krishi portal). After this, ask the farmer for the OTP and call
    check_bihar_scheme_status_with_otp with the same application_number.

    Args:
        application_number: The farmer's Bihar scheme application / registration number, e.g. "350583549".
    """
    application_number = normalize_application_number(application_number)
    if not application_number:
        return "Please ask the farmer for their Bihar scheme application (registration) number."
    if not _APPLICATION_RE.fullmatch(application_number):
        raise ModelRetry("application_number looks invalid. Pass only the application number the farmer gave, e.g. '350583549'.")

    transaction_id = status_transaction_id(ctx.deps.session_id, application_number)
    lf_update_current_observation(
        metadata={"tool": "bihar_scheme.init", "domain": _scheme_domain(), "transaction_id": transaction_id}
    )
    try:
        envelopes = await _post("init", build_status_init_payload(ctx, transaction_id, application_number))
    except ValueError as e:
        logger.error("Bihar scheme status config error: %s", e)
        return "Bihar scheme status is not configured. Set BAP_ENDPOINT, BAP_ID, and BAP_URI."
    except _BiharStatusUnavailable as e:
        return str(e)

    sent, text = format_init_response(envelopes)
    if sent:
        remember(ctx, SESSION_SECTION, application_number=application_number, otp_step="sent", status_summary=None)
    lf_update_current_observation(metadata={"tool": "bihar_scheme.init", "otp_sent": sent})
    return text


@observe(name="tool:check_bihar_scheme_status_with_otp", as_type="tool")
async def check_bihar_scheme_status_with_otp(
    ctx: RunContext[FarmerContext], application_number: str, otp: str
) -> str:
    """Get the Bihar Krishi scheme application status using the OTP the farmer received.

    Call only after initiate_bihar_scheme_status_check succeeded for the same application_number.

    Args:
        application_number: The same application number used in initiate_bihar_scheme_status_check.
        otp: The OTP the farmer received on their registered mobile (digits only).
    """
    application_number = normalize_application_number(application_number)
    if not application_number:
        return "Please ask the farmer for their Bihar scheme application (registration) number."
    otp_clean = re.sub(r"\s", "", to_ascii_digits(otp or ""))
    if not _OTP_RE.fullmatch(otp_clean):
        raise ModelRetry("Invalid OTP format. Pass only the digits of the OTP the farmer received by SMS.")

    transaction_id = status_transaction_id(ctx.deps.session_id, application_number)
    lf_update_current_observation(
        metadata={"tool": "bihar_scheme.status", "domain": _scheme_domain(), "transaction_id": transaction_id}
    )
    try:
        envelopes = await _post("status", build_status_payload(ctx, transaction_id, otp_clean))
    except ValueError as e:
        logger.error("Bihar scheme status config error: %s", e)
        return "Bihar scheme status is not configured. Set BAP_ENDPOINT, BAP_ID, and BAP_URI."
    except _BiharStatusUnavailable as e:
        return str(e)

    summary, text = format_status_response(envelopes)
    if summary:
        # The OTP is used up once a status comes back; no step stays open.
        remember(ctx, SESSION_SECTION, application_number=application_number, otp_step=None, **summary)
    lf_update_current_observation(metadata={"tool": "bihar_scheme.status", "has_status": summary is not None})
    return text
