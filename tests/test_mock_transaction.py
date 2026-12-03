"""Mock transaction lookup: the assistant profile's ID-based skill (fixture data, no network)."""
import asyncio
from types import SimpleNamespace

CTX = SimpleNamespace(deps=SimpleNamespace(session_id='s', user_id='u'))


def _lookup(transaction_id):
    from agents.tools.mock_transaction import mock_transaction_lookup
    return asyncio.run(mock_transaction_lookup(CTX, transaction_id))


def test_lookup_known_id():
    result = _lookup('AB1234')
    assert result['status'] == 'found'
    assert set(result['record']) == {'id', 'type', 'status', 'amount', 'date', 'next_step'}
    assert result['record']['id'] == 'AB1234'


def test_lookup_normalises_id():
    assert _lookup('ab 12-34')['record']['id'] == 'AB1234'


def test_lookup_unknown_id():
    assert _lookup('zz-0000') == {'status': 'not_found', 'transaction_id': 'ZZ0000'}


def test_not_enabled_for_chat_or_voice():
    from agents.skill_policy import SkillState
    from agents.tools import TOOLS
    assert 'mock_transaction_lookup' in {tool.name for tool in TOOLS}
    for agent in ('chat', 'voice'):
        state = SkillState(agent=agent)
        assert 'transaction.lookup' not in state.permitted
        assert 'mock_transaction_lookup' not in state.allowed_tools
