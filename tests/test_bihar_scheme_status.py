"""Bihar scheme application status: init (OTP sent) -> status (OTP checked), same transaction_id."""
import asyncio
from types import SimpleNamespace

import pytest
from pydantic_ai import ModelRetry

from agents.deps import FarmerContext
from agents.tools import bihar_vistaar as bv

ON_INIT = {"context": {"action": "on_init"}, "message": {"order": {"provider": {"id": "dfs-schemes"}, "items": [{
    "id": "350583549",
    "tags": [{"descriptor": {"code": "otp_status", "short_desc": "An OTP has been sent (ending 1234)."}}]}]}}}

ON_STATUS = {"context": {"action": "on_status"}, "message": {"order": {
    "id": "350583549", "status": "COMPLETE",
    "provider": {"id": "dfs-schemes", "descriptor": {"name": "Bihar Krishi — Schemes"}},
    "items": [{"id": "DFS-SC-000007", "descriptor": {"name": "DFS-SC-000007"},
               "fulfillment_ids": ["DFS-APP-2026-11-21-010310"]}],
    "fulfillments": [{
        "id": "DFS-APP-2026-11-21-010310", "type": "SCHEME_APPLICATION",
        "state": {"descriptor": {"code": "APPROVED", "name": "APPROVED", "long_desc": "Accepted at all levels"}},
        "tags": [
            {"descriptor": {"code": f"status_step_{n}", "name": name},
             "list": [{"descriptor": {"code": "step"}, "value": str(n)},
                      {"descriptor": {"code": "name"}, "value": name},
                      {"descriptor": {"code": "status"}, "value": "ACCEPT"}]}
            for n, name in [(3, "District Agriculture Officer"), (1, "Agriculture Coordinator"),
                            (2, "Block Agriculture Officer")]
        ]}]}}}

INVALID_OTP = {"context": {"action": "on_status"},
               "error": {"code": "INVALID_OTP", "message": "The OTP is incorrect or has expired."}}


@pytest.fixture
def calls(monkeypatch):
    monkeypatch.setenv("BAP_ENDPOINT", "http://bap/search")
    monkeypatch.setenv("BAP_ID", "bap-network-bihar")
    monkeypatch.setenv("BAP_URI", "http://onix-adapter:8081/bap/receiver")
    sent, replies = [], []

    async def fake_post(action, payload):
        sent.append((action, payload))
        return bv._envelopes(replies.pop(0))

    monkeypatch.setattr(bv, "_post", fake_post)
    return SimpleNamespace(sent=sent, replies=replies)


def make_ctx():
    return SimpleNamespace(deps=FarmerContext(session_id="s1", query="q"))


def test_init_then_status_share_transaction_and_payload_shapes(calls):
    ctx = make_ctx()
    calls.replies.extend([{"responses": [ON_INIT]}, {"responses": [ON_STATUS]}])

    text = asyncio.run(bv.initiate_bihar_scheme_status_check(ctx, " 350583549 "))
    assert "OTP has been sent" in text
    assert ctx.deps.session_state["bihar_scheme"] == {"application_number": "350583549", "otp_step": "sent"}

    text = asyncio.run(bv.check_bihar_scheme_status_with_otp(ctx, "350583549", "123456"))
    (a1, init), (a2, status) = calls.sent
    assert (a1, a2) == ("init", "status")
    assert init["context"]["transaction_id"] == status["context"]["transaction_id"]
    assert init["context"]["message_id"] != status["context"]["message_id"]
    assert init["context"]["domain"] == "bihar-scheme:oan"
    for c in (init["context"], status["context"]):
        assert c["bpp_id"] == "bpp-network-bihar"
        assert c["bpp_uri"] == "https://bv-adapter.biharkrishi.in/bpp/receiver"
    reg = init["message"]["order"]["fulfillments"][0]["customer"]["person"]["tags"][0]
    assert reg["descriptor"]["code"] == "reg-details"
    assert reg["list"] == [{"descriptor": {"code": "reg-number"}, "value": "350583549"}]
    assert status["message"] == {"order_id": "123456"}

    assert "Current status: APPROVED — Accepted at all levels" in text
    assert text.index("1. Agriculture Coordinator: ACCEPT") < text.index("3. District Agriculture Officer: ACCEPT")
    assert "scheme DFS-SC-000007" in text
    section = ctx.deps.session_state["bihar_scheme"]
    assert "otp_step" not in section and "123456" not in str(section)
    assert section["status_summary"][0]["status"] == "APPROVED"


def test_wrong_otp_returns_error_and_keeps_otp_step(calls):
    ctx = make_ctx()
    calls.replies.extend([[ON_INIT], {"responses": [INVALID_OTP]}])
    asyncio.run(bv.initiate_bihar_scheme_status_check(ctx, "350583549"))
    text = asyncio.run(bv.check_bihar_scheme_status_with_otp(ctx, "350583549", "000000"))
    assert text.startswith("Error (INVALID_OTP)")
    assert ctx.deps.session_state["bihar_scheme"]["otp_step"] == "sent"


def test_init_error_stores_nothing(calls):
    ctx = make_ctx()
    calls.replies.append({"error": {"code": "NOT_FOUND", "message": "Unknown application number."}})
    text = asyncio.run(bv.initiate_bihar_scheme_status_check(ctx, "9999"))
    assert "Unknown application number" in text
    assert ctx.deps.session_state.get("bihar_scheme", {}) == {}


def test_bad_otp_format_retries(calls):
    with pytest.raises(ModelRetry):
        asyncio.run(bv.check_bihar_scheme_status_with_otp(make_ctx(), "350583549", "12ab"))
    assert calls.sent == []


def test_bap_url_strips_action_suffix(monkeypatch):
    monkeypatch.setenv("BAP_ENDPOINT", "http://bap/search/")
    assert bv._bap_url("init") == "http://bap/init"
    monkeypatch.setenv("BAP_ENDPOINT", "http://bap")
    assert bv._bap_url("status") == "http://bap/status"


def test_otp_masked_in_logs():
    payload = {"context": {}, "message": {"order_id": "123456"}}
    assert bv._loggable(payload)["message"]["order_id"] == "******"
    assert payload["message"]["order_id"] == "123456"
