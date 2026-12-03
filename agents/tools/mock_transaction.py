"""Mock transaction lookup for the assistant profile: fixture records by ID, no network.

Stands in for a real transaction backend (orders, applications, payments, bookings) until one exists.
Records live in assets/mocks/transactions.json.
"""
import json
import re
from functools import lru_cache
from pathlib import Path

from pydantic_ai.tools import RunContext

from agents.deps import FarmerContext

FIXTURES = Path(__file__).resolve().parents[2] / 'assets/mocks/transactions.json'


@lru_cache(maxsize=1)
def _records() -> dict[str, dict]:
    return {record['id']: record for record in json.loads(FIXTURES.read_text())}


def normalise_id(transaction_id: str) -> str:
    """Spoken IDs arrive with spaces, hyphens and any case: 'ab 12-34' -> 'AB1234'."""
    return re.sub(r'[^A-Za-z0-9]', '', transaction_id or '').upper()


async def mock_transaction_lookup(ctx: RunContext[FarmerContext], transaction_id: str) -> dict:
    """Look up a transaction (order, application, payment or booking) by its ID.

    Args:
        transaction_id: The ID the user gave, as spoken (letters and digits).

    Returns:
        {"status": "found", "record": {id, type, status, amount, date, next_step}} or
        {"status": "not_found", "transaction_id": <normalised ID>}.
    """
    key = normalise_id(transaction_id)
    record = _records().get(key)
    if record is None:
        return {'status': 'not_found', 'transaction_id': key}
    return {'status': 'found', 'record': dict(record)}
