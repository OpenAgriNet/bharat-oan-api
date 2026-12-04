"""Mock transaction lookup: the assistant profile's ID-based skill (fixture data, no network)."""
import asyncio
import json
from pathlib import Path
from types import SimpleNamespace

CTX = SimpleNamespace(deps=SimpleNamespace(session_id='s', user_id='u'))
FIELDS = {'id', 'category', 'type', 'status', 'details', 'amount', 'date', 'provider', 'history', 'related_id',
          'next_step'}


def _lookup(transaction_id):
    from agents.tools.mock_transaction import mock_transaction_lookup
    return asyncio.run(mock_transaction_lookup(CTX, transaction_id))


def test_fixtures_cover_every_category_and_prefix():
    records = json.loads((Path(__file__).resolve().parents[1] / 'assets/mocks/transactions.json').read_text())
    from agents.tools.mock_transaction import PREFIXES
    assert {r['category'] for r in records} == set(PREFIXES.values()) == {'order', 'application', 'payment', 'booking'}
    for r in records:
        assert set(r) == FIELDS, r['id']
        assert PREFIXES[r['id'][:2]] == r['category'], r['id']
        assert r['related_id'] is None or r['related_id'] in {x['id'] for x in records}


def test_lookup_known_id_with_related_record():
    result = _lookup('OR1024')
    assert result['status'] == 'found'
    assert set(result['record']) == FIELDS and result['record']['category'] == 'order'
    assert result['related'] == {'id': 'PY3301', 'type': 'order payment', 'status': 'successful'}


def test_lookup_without_related_record():
    assert 'related' not in _lookup('BK4401')


def test_lookup_normalises_spoken_id():
    assert _lookup('or 10-24')['record']['id'] == 'OR1024'
    assert _lookup('O R 1 0 2 4')['record']['id'] == 'OR1024'


def test_lookup_unknown_id_with_valid_format():
    assert _lookup('BK-9999') == {'status': 'not_found', 'transaction_id': 'BK9999'}


def test_lookup_wrong_format_gets_a_hint():
    result = _lookup('PM 2026 001')
    assert result['status'] == 'not_found' and result['transaction_id'] == 'PM2026001'
    assert 'OR' in result['hint'] and 'four digits' in result['hint']


def test_not_enabled_for_chat_or_voice():
    from agents.skill_policy import SkillState
    from agents.tools import TOOLS
    assert 'mock_transaction_lookup' in {tool.name for tool in TOOLS}
    for agent in ('chat', 'voice'):
        state = SkillState(agent=agent)
        assert 'transaction.lookup' not in state.permitted
        assert 'mock_transaction_lookup' not in state.allowed_tools
