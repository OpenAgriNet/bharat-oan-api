"""Post ICAR advisory POP usage to docs-pipeline (POST /usage/advisory) for its POP usage table.

Off unless DOCS_PIPELINE_URL and ADVISORY_USAGE_API_KEY are both set. Fire-and-forget: a failed
post is logged and never affects the farmer's answer.
"""
import asyncio
import os
from typing import Any, Dict, List

import httpx

from helpers.utils import get_logger

logger = get_logger(__name__)

_pending: set = set()  # keeps background posts alive until they finish


def passage_refs(results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """The POP passages among results (only ICAR advisories have a pop_id)."""
    return [
        {"pop_id": r["pop_id"], "chunk_id": r.get("chunk_id") or "", "provider_id": r.get("provider_id") or ""}
        for r in results
        if r.get("pop_id") not in (None, "")
    ]


def post(event: Dict[str, Any]) -> None:
    """Send one usage event in the background; skipped when off or when it holds no POP passage."""
    url = (os.getenv("DOCS_PIPELINE_URL") or "").strip().rstrip("/")
    key = (os.getenv("ADVISORY_USAGE_API_KEY") or "").strip()
    if not url or not key or not (event.get("returned") or event.get("used")):
        return
    task = asyncio.get_running_loop().create_task(_send(f"{url}/usage/advisory", key, event))
    _pending.add(task)
    task.add_done_callback(_pending.discard)


async def _send(url: str, key: str, event: Dict[str, Any]) -> None:
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            response = await client.post(url, json=[event], headers={"x-api-key": key})
            response.raise_for_status()
    except Exception as exc:  # usage stats must never break an answer
        logger.warning("advisory usage post failed: %s", exc)
