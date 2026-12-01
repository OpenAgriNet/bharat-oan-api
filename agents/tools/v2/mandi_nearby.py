"""Mandi prices near the farmer's point: one discover, then one select that Agmarknet's
nearby endpoint answers. Loaded when MANDI_V2_FLOW=nearby; see migration-plan/mandi/plan.md."""
import math
import re
from typing import Dict, List, Optional, Tuple

import httpx
from dotenv import load_dotenv
from langfuse import observe
from pydantic_ai import ModelRetry, UnexpectedModelBehavior
from pydantic_ai.tools import RunContext

from agents.deps import FarmerContext
from agents.tools.mandi import _build_merged_response, _range_too_long, _resolve_date_range
from agents.tools.v2.mandi import (
    _OFFER_ID,
    _SCHEMA_CONTEXT,
    _SCHEMA_TYPE,
    _SEARCH_RADIUS_METERS,
    _context,
    _empty_output,
    _haversine_km,
    _is_empty_result_nack,
    _post,
    _resource_point,
    _to_iso_window,
    _to_mandi_item,
)
from helpers.langfuse_tracing import lf_update_current_observation
from helpers.utils import get_logger

load_dotenv()

logger = get_logger(__name__)

# v1's rule: a mandi this close to the farmer's point is the place they asked about.
_SAME_PLACE_MAX_KM = 10.0

# Words that do not name a place: "APMC Pune", "Krishi Upaj Mandi Samiti".
_GENERIC_PLACE_WORDS = {"apmc", "mandi", "market", "samiti", "krishi", "upaj", "yard", "sub", "main"}


def _place_words(value: Optional[str]) -> List[str]:
    return [w for w in re.split(r"[^a-z0-9]+", (value or "").lower()) if w and w not in _GENERIC_PLACE_WORDS]


def _name_matches(requested: str, market: str, district: str, state: str) -> bool:
    """True when every place word the farmer gave is in the mandi, district or state name."""
    wanted = _place_words(requested)
    found = set(_place_words(market) + _place_words(district) + _place_words(state))
    return bool(wanted) and all(word in found for word in wanted)


async def _discover_nearby_mandis(latitude: float, longitude: float) -> List[dict]:
    """Every mandi within the radius, nearest first, with its provider and point."""
    body = {
        "context": _context("discover"),
        "message": {
            "intent": {
                "filters": {
                    "type": "jsonpath",
                    "expression": (
                        "$.catalogs[*].resources[*] ? ("
                        '@.resourceAttributes.subjectCategories[*] == "Market" && '
                        '@.resourceAttributes.informationMode == "OnDemand")'
                    ),
                },
                "spatial": [
                    {
                        "op": "S_DWITHIN",
                        "targets": "$.catalogs[*].resources[*].resourceAttributes.coverageAreas[*]",
                        "geometry": {"type": "Point", "coordinates": [longitude, latitude]},
                        "distanceMeters": _SEARCH_RADIUS_METERS,
                        "quantifier": "ANY",
                    }
                ],
            }
        },
    }
    payload = await _post("discover", body)

    mandis = []
    for catalog in payload.get("message", {}).get("catalogs", []) or []:
        provider = catalog.get("provider") or {}
        for resource in catalog.get("resources", []) or []:
            point = _resource_point(resource)
            distance = _haversine_km(latitude, longitude, *point) if point else math.inf
            mandis.append({"resource": resource, "provider": provider, "distance_km": distance})
    mandis.sort(key=lambda mandi: mandi["distance_km"])
    logger.info(f"Mandi nearby: discover found {len(mandis)} mandis within {_SEARCH_RADIUS_METERS} m")
    return mandis


def _crop_at(mandi: dict, commodity_name: str) -> Optional[Tuple[str, str]]:
    wanted = (commodity_name or "").strip().casefold()
    for crop in (mandi["resource"].get("resourceAttributes") or {}).get("supportedCommodities") or []:
        if (crop.get("name") or "").strip().casefold() == wanted and crop.get("code"):
            return str(crop["code"]), crop["name"]
    return None


def _nearest_trading(mandis: List[dict], commodity_name: str) -> Optional[Tuple[dict, str, str]]:
    """The nearest mandi that lists the crop, and the crop's code and name from its list."""
    for mandi in mandis:
        crop = _crop_at(mandi, commodity_name)
        if crop:
            return mandi, crop[0], crop[1]
    return None


async def _select_near_point(
    mandi: dict, code: str, name: str, latitude: float, longitude: float, from_date: str, to_date: str
) -> List[dict]:
    """One select with the farmer's point; returns the priced resources Agmarknet sent."""
    resource = mandi["resource"]
    starts_at, ends_at = _to_iso_window(from_date, to_date)
    market_name = ((resource.get("resourceAttributes") or {}).get("market") or {}).get("marketName")
    request_attrs = {
        "@context": _SCHEMA_CONTEXT,
        "@type": _SCHEMA_TYPE,
        "informationMode": "OnDemand",
        "subjectCategories": ["Market"],
        "supportedCommodities": [{"code": code, "name": name}],
        "supportedPriceFields": ["Minimum", "Maximum", "Modal"],
        # The farmer's point, not the mandi's: Agmarknet searches outward from it.
        "coverageAreas": [{"type": "Point", "coordinates": [longitude, latitude]}],
        "market": {"marketName": market_name} if market_name else {},
        "validity": {"startsAt": starts_at, "endsAt": ends_at},
    }
    body = {
        "context": _context("select"),
        "message": {
            "contract": {
                "status": {"code": "ACTIVE", "name": "active"},
                "commitments": [
                    {
                        "status": {"descriptor": {"code": "ACTIVE", "name": "active"}},
                        "resources": [
                            {"id": resource.get("id"), "quantity": {"count": 1}, "resourceAttributes": request_attrs}
                        ],
                        "offer": {"id": _OFFER_ID, "resourceIds": [resource.get("id")], "provider": mandi["provider"]},
                    }
                ],
            }
        },
    }
    try:
        payload = await _post("select", body)
    except httpx.HTTPStatusError as e:
        if _is_empty_result_nack(e.response):
            logger.warning(f"Mandi nearby: treating the select failure as no data: {e.response.text[:300]}")
            return []
        raise

    priced = []
    for commitment in payload.get("message", {}).get("contract", {}).get("commitments", []) or []:
        for res in commitment.get("resources", []) or []:
            attrs = res.get("resourceAttributes") or {}
            if attrs.get("informationMode") == "Direct" and attrs.get("prices"):
                priced.append(res)
    return priced


def _place_status(location_name: str, priced: List[dict], mandis: List[dict]) -> Dict[str, str]:
    """data_found when the returned mandi is the place asked about, else nearby_only.
    v1 makes this check in pv-backend; v2 has no backend in the path, so the chat makes it."""
    markets = [(r.get("resourceAttributes") or {}).get("market") or {} for r in priced]
    first = markets[0]
    market, district, state = first.get("marketName") or "", first.get("district") or "", first.get("state") or ""
    named = any(
        _name_matches(location_name, m.get("marketName") or "", m.get("district") or "", m.get("state") or "")
        for m in markets
    )

    distance = None
    for mandi in mandis:
        listed = ((mandi["resource"].get("resourceAttributes") or {}).get("market") or {}).get("marketName") or ""
        if listed.strip().casefold() == market.strip().casefold() and mandi["distance_km"] != math.inf:
            distance = mandi["distance_km"]
            break
    if distance is None:
        logger.info(f"Mandi nearby: {market!r} is not in discover's answer, so only its name is compared")

    close = distance is not None and distance <= _SAME_PLACE_MAX_KM
    status = "data_found" if named or close else "nearby_only"
    logger.info(f"Mandi nearby: {market!r} for {location_name!r} is {status} (named={named}, distance_km={distance})")
    context = {"status": status, "market": market, "district": district, "state": state}
    if distance is not None:
        context["distance_km"] = f"{distance:.1f}"
    return context


@observe(name="tool:get_mandi_prices", as_type="tool")
async def get_mandi_prices(
    ctx: RunContext[FarmerContext],
    latitude: float,
    longitude: float,
    location_name: str,
    commodity_name: str,
    price_date: Optional[str] = None,
    price_date_to: Optional[str] = None,
    include_nearby_mandis: bool = False,
) -> str:
    """Get mandi prices for a specific commodity near a location.

    Use this tool to fetch commodity price information from nearby mandis (agricultural markets).
    Use forward_geocode for coordinates and location_name (city or district from the query).
    Use search_commodity to resolve the English commodity name (the name column, e.g. Onion).

    Args:
        latitude (float): Latitude of the location
        longitude (float): Longitude of the location
        location_name (str): City or district name (e.g. Jaipur, Pune); when the farmer names a
            specific mandi, pass the mandi name (e.g. Azadpur) so the result says whether that
            mandi itself has data
        commodity_name (str): English commodity name from search_commodity (e.g. Onion)
        price_date (str): Optional price date in DD-MM-YYYY; pass for today/yesterday/specific dates.
            For a date range ("from 01-07-2026 to 10-07-2026") pass the start date here.
        price_date_to (str): Optional end date in DD-MM-YYYY; pass only for a date range, together
            with price_date as the start date (e.g. price_date=01-07-2026, price_date_to=10-07-2026).
            A range may span at most 30 days.
        include_nearby_mandis (bool): Pass true only after the farmer has chosen to see prices
            from the nearest mandi with data, following a NO_DATA_AT_REQUESTED_MANDI result.

    Returns:
        str: Formatted mandi price data for the requested commodity and location
    """
    too_long = _range_too_long(price_date, price_date_to)
    if too_long:
        return too_long

    def no_data() -> str:
        return _empty_output(commodity_name, location_name, price_date, price_date_to, include_nearby_mandis)

    try:
        from_date, to_date = _resolve_date_range(price_date, price_date_to)
        lf_update_current_observation(
            input={
                "latitude": latitude,
                "longitude": longitude,
                "location_name": location_name,
                "commodity_name": commodity_name,
                "price_date": price_date,
                "price_date_to": price_date_to,
                "include_nearby_mandis": include_nearby_mandis,
                "from_date": from_date,
                "to_date": to_date,
            },
            metadata={"tool": "mandi.prices", "beckn_version": "v2", "mandi_flow": "nearby"},
        )

        mandis = await _discover_nearby_mandis(latitude, longitude)
        trading = _nearest_trading(mandis, commodity_name)
        if not trading:
            logger.info(f"Mandi nearby: no mandi within reach lists {commodity_name!r}")
            return no_data()
        mandi, code, name = trading

        priced = await _select_near_point(mandi, code, name, latitude, longitude, from_date, to_date)
        if not priced:
            return no_data()

        search_context = {
            "commodity": commodity_name,
            "requested_location": location_name,
            **_place_status(location_name, priced, mandis),
        }
        items = [item for item in (_to_mandi_item(r) for r in priced) if item]
        response = _build_merged_response({"context": _context("select")}, items)
        return response.format_output(
            requested_price_date=price_date,
            requested_price_date_to=price_date_to,
            search_context=search_context,
            include_nearby_mandis=include_nearby_mandis,
        )

    except httpx.TimeoutException:
        logger.error("Mandi nearby request timed out")
        return "Mandi price request timed out. Please try again."
    except httpx.HTTPStatusError as e:
        logger.error(f"Mandi nearby request failed: {e.response.status_code} {e.response.text[:500]}")
        return f"Mandi price request failed: {e.response.status_code}"
    except httpx.RequestError as e:
        logger.error(f"Mandi nearby request failed: {e}")
        return f"Mandi price request failed: {str(e)}"
    except UnexpectedModelBehavior:
        logger.warning("Mandi nearby request exceeded retry limit")
        return "Mandi price data is temporarily unavailable. Please try again later."
    except Exception as e:
        logger.error(f"Error getting mandi prices (nearby): {e}")
        raise ModelRetry(f"Unexpected error in mandi price request. {str(e)}")
