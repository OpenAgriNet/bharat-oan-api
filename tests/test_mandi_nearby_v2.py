import asyncio
import json
from types import SimpleNamespace

import httpx
import pytest

from agents.tools.v2 import mandi_nearby

CTX = SimpleNamespace(deps=SimpleNamespace(session_id="s", question_id="q"))

MATHERAN = (18.99, 73.27)

PROVIDER = {"id": "agmarknet", "descriptor": {"name": "Agmarknet Vistaar"}}


def _mandi(resource_id, name, lat, lon, crops):
    return {
        "id": resource_id,
        "descriptor": {"name": f"{name} mandi prices"},
        "resourceAttributes": {
            "informationMode": "OnDemand",
            "subjectCategories": ["Market"],
            "market": {"marketName": name},
            "coverageAreas": [{"type": "Point", "coordinates": [lon, lat]}],
            "supportedCommodities": [{"code": code, "name": crop} for code, crop in crops],
        },
    }


# Points as the published catalog has them; APMC Panvel is 16.7 km from Matheran.
PANVEL = _mandi("resource:mandi-price:market:1631", "APMC Panvel", 18.98089874, 73.11139344,
                [("65", "Tomato"), ("23", "Onion")])
KARJAT = _mandi("resource:mandi-price:market:9001", "Karjat", 18.91, 73.33, [("23", "Onion")])

DISCOVER = {"message": {"catalogs": [{"provider": PROVIDER, "resources": [KARJAT, PANVEL]}]}}


def _priced(variety, modal, market="APMC Panvel", district="Raigad", state="Maharashtra"):
    return {
        "id": f"res:agmarknet:{market}:{variety}",
        "resourceAttributes": {
            "informationMode": "Direct",
            "supportedCommodities": [{"code": "65", "name": "Tomato"}],
            "market": {"marketName": market, "district": district, "state": state},
            "variety": variety,
            "arrivalDate": "2026-11-30",
            "prices": {"minimum": modal - 250, "maximum": modal + 250, "modal": modal,
                       "currency": "INR", "unit": "Rs./Qtl"},
        },
    }


def _on_select(*resources):
    return {"message": {"contract": {"commitments": [{"resources": list(resources)}]}}}


class FakeAdapter:
    def __init__(self, discover=DISCOVER, select=None, select_error=None):
        self.discover = discover
        self.select = select if select is not None else _on_select(_priced("Local", 1750), _priced("Hybrid", 1900))
        self.select_error = select_error
        self.calls = []

    async def __call__(self, action, body):
        self.calls.append((action, body))
        if action == "discover":
            return self.discover
        if self.select_error:
            raise self.select_error
        return self.select

    def bodies(self, action):
        return [body for called, body in self.calls if called == action]


@pytest.fixture
def adapter(monkeypatch):
    fake = FakeAdapter()
    monkeypatch.setattr(mandi_nearby, "_post", fake)
    monkeypatch.setattr(mandi_nearby, "lf_update_current_observation", lambda **kwargs: None)
    return fake


def _ask(location_name="Matheran", point=MATHERAN, commodity="Tomato", include_nearby=False):
    return asyncio.run(mandi_nearby.get_mandi_prices(
        CTX, point[0], point[1], location_name, commodity,
        price_date="30-11-2026", include_nearby_mandis=include_nearby))


def test_discover_asks_by_point_only(adapter):
    _ask()
    discover, = adapter.bodies("discover")
    intent = discover["message"]["intent"]
    assert "supportedCommodities" not in intent["filters"]["expression"]
    assert intent["spatial"][0]["geometry"]["coordinates"] == [MATHERAN[1], MATHERAN[0]]


def test_one_select_carries_the_farmers_point_and_the_crop_code_from_discover(adapter):
    _ask(include_nearby=True)
    select, = adapter.bodies("select")
    commitment = select["message"]["contract"]["commitments"][0]
    attributes = commitment["resources"][0]["resourceAttributes"]
    assert attributes["coverageAreas"] == [{"type": "Point", "coordinates": [MATHERAN[1], MATHERAN[0]]}]
    assert attributes["supportedCommodities"] == [{"code": "65", "name": "Tomato"}]
    assert attributes["validity"]["startsAt"].startswith("2026-11-30")
    assert commitment["resources"][0]["id"] == PANVEL["id"]
    assert commitment["offer"]["provider"] == PROVIDER


def test_a_crop_no_nearby_mandi_trades_is_no_data_without_a_select(adapter):
    output = _ask(commodity="Saffron")
    assert "[Status: NO_DATA]" in output
    assert adapter.bodies("select") == []


def test_the_mandi_asked_for_by_name_shows_its_prices(adapter):
    output = _ask(location_name="Panvel")
    assert "NO_DATA_AT_REQUESTED_MANDI" not in output
    assert "1750" in output


def test_a_mandi_within_10_km_counts_as_the_farmers_own(adapter):
    output = _ask(location_name="Kamothe", point=(19.02, 73.10))
    assert "NO_DATA_AT_REQUESTED_MANDI" not in output
    assert "1750" in output


def test_another_mandi_is_offered_before_its_prices_are_shown(adapter):
    output = _ask()
    assert "[Status: NO_DATA_AT_REQUESTED_MANDI]" in output
    assert "APMC Panvel" in output and "about 16.7 km away" in output
    assert "1750" not in output


def test_the_other_mandis_prices_are_shown_after_the_farmer_agrees(adapter):
    output = _ask(include_nearby=True)
    assert "1750" in output
    assert "Nearest mandi with data" in output


def test_every_variety_is_shown(adapter):
    output = _ask(location_name="Panvel")
    assert "Local" in output and "Hybrid" in output


def test_an_empty_answer_reads_as_no_data(adapter):
    adapter.select = _on_select()
    assert "[Status: NO_DATA]" in _ask()


def test_agmarknets_no_data_error_reads_as_no_data(adapter):
    request = httpx.Request("POST", "http://adapter/select")
    nack = httpx.Response(502, request=request, content=json.dumps(
        {"message": {"status": "NACK", "error": {"code": "NET_DOWNSTREAM_UNAVAILABLE"}}}))
    adapter.select_error = httpx.HTTPStatusError("502", request=request, response=nack)
    assert "[Status: NO_DATA]" in _ask()


def test_the_nearby_flow_is_loaded_only_when_asked_for(monkeypatch):
    import importlib

    import agents.tools
    from agents.tools import mandi as v1
    from agents.tools.v2 import mandi as v2

    monkeypatch.setenv("MANDI_BECKN_VERSION", "v2")
    monkeypatch.setenv("MANDI_V2_FLOW", "nearby")
    assert importlib.reload(agents.tools).get_mandi_prices is mandi_nearby.get_mandi_prices
    monkeypatch.delenv("MANDI_V2_FLOW")
    assert importlib.reload(agents.tools).get_mandi_prices is v2.get_mandi_prices
    monkeypatch.delenv("MANDI_BECKN_VERSION")
    assert importlib.reload(agents.tools).get_mandi_prices is v1.get_mandi_prices
