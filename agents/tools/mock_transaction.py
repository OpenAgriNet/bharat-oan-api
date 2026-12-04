"""Mock transaction lookup for the assistant profile: fixture records by ID, no network.

Stands in for a real backend for this service's own transactions until one exists: input orders, service and
subsidy applications, payments and refunds, and equipment, drone and storage bookings. Government schemes with
their own status tools (PM-KISAN, PMFBY, AIF, SMAM, Farmer Field School, grievances) are not covered here.
Records live in assets/mocks/transactions.json.
"""
import json
import re
from functools import lru_cache
from pathlib import Path

from pydantic_ai.tools import RunContext

from agents.deps import FarmerContext

FIXTURES = Path(__file__).resolve().parents[2] / 'assets/mocks/transactions.json'
# ID = two-letter prefix for the category + four digits, e.g. OR1024.
PREFIXES = {'OR': 'order', 'AP': 'application', 'PY': 'payment', 'BK': 'booking'}
ID_FORMAT = re.compile(r'(OR|AP|PY|BK)\d{4}')
FORMAT_HINT = ('IDs are two letters and four digits: OR for orders, AP for applications, PY for payments and '
               'refunds, BK for bookings (e.g. OR1024).')


@lru_cache(maxsize=1)
def _records() -> dict[str, dict]:
    return {record['id']: record for record in json.loads(FIXTURES.read_text())}


def normalise_id(transaction_id: str) -> str:
    """Spoken IDs arrive with spaces, hyphens and any case: 'or 10-24' -> 'OR1024'."""
    return re.sub(r'[^A-Za-z0-9]', '', transaction_id or '').upper()


async def mock_transaction_lookup(ctx: RunContext[FarmerContext], transaction_id: str) -> dict:
    """Look up one of the farmer's orders, applications, payments/refunds or bookings on this service by its ID.

    Not for PM-KISAN, PMFBY, AIF, SMAM, Farmer Field School or grievance status: those have their own tools.

    Args:
        transaction_id: The ID the user gave, as spoken: two letters (OR, AP, PY or BK) and four digits.

    Returns:
        {"status": "found", "record": {id, category, type, status, details, amount, date, provider,
         history: [{date, event}], related_id, next_step}, "related": {id, type, status} (only if linked)} or
        {"status": "not_found", "transaction_id": <normalised ID>, "hint": <ID format> (only if malformed)}.
    """
    key = normalise_id(transaction_id)
    records = _records()
    record = records.get(key)
    if record is None:
        result = {'status': 'not_found', 'transaction_id': key}
        if not ID_FORMAT.fullmatch(key):
            result['hint'] = FORMAT_HINT
        return result
    result = {'status': 'found', 'record': json.loads(json.dumps(record))}
    linked = records.get(record.get('related_id') or '')
    if linked:
        result['related'] = {'id': linked['id'], 'type': linked['type'], 'status': linked['status']}
    return result
