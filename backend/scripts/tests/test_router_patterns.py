"""CUSTOM: router model patterns match the latest user message only, unless the router model turns
`patterns_latest_message` off (then they match the whole conversation, as upstream does).

Run: cd backend && DATABASE_URL=sqlite:///<scratch>/t.db uv run --with pytest python -m pytest scripts/tests/test_router_patterns.py -q
"""

import asyncio

import pytest

from open_webui.routers.configs import RouterModelMeta
from open_webui.utils import router_models

POLICY_PATTERN = r'\bpolic(y|ies)\b'

# Five attendance turns would look the same; one is enough to show the earlier reply mentions "policy".
CONVERSATION = [
    {'role': 'user', 'content': 'what is the maternity leave policy?'},
    {'role': 'assistant', 'content': 'As per the leave policy, maternity leave is 26 weeks.'},
    {'role': 'user', 'content': 'what is my leave balance?'},
]


def router_model(**meta):
    return {
        'id': 'hr-router',
        'name': 'HR router',
        'meta': {
            'routes': [
                {'model_id': 'hr-policy', 'pattern': POLICY_PATTERN},
                {'model_id': 'attendance'},
            ],
            **meta,
        },
        'config': {},
    }


def resolve(monkeypatch, model, messages):
    async def get_router_model(model_id):
        return model

    monkeypatch.setattr(router_models, 'get_router_model', get_router_model)
    return asyncio.run(router_models.resolve_router_model(None, 'hr-router', {'messages': messages}, None))


@pytest.mark.parametrize(
    'meta',
    [{}, {'patterns_latest_message': True}],
    ids=['setting missing (saved before the change)', 'setting on'],
)
def test_earlier_turns_do_not_trigger_patterns(monkeypatch, meta):
    assert resolve(monkeypatch, router_model(**meta), CONVERSATION) == ('attendance', None)


def test_whole_conversation_when_switched_off(monkeypatch):
    model = router_model(patterns_latest_message=False)
    assert resolve(monkeypatch, model, CONVERSATION) == ('hr-policy', None)


def test_latest_user_message_still_matches(monkeypatch):
    messages = CONVERSATION[:2] + [{'role': 'user', 'content': 'and the paternity leave policy?'}]
    assert resolve(monkeypatch, router_model(), messages) == ('hr-policy', None)


def test_latest_user_message_found_behind_assistant_turn():
    messages = CONVERSATION + [{'role': 'assistant', 'content': 'policy'}]
    assert router_models.get_pattern_messages(messages, True) == [CONVERSATION[2]]


def test_no_user_message_matches_nothing():
    assert router_models.get_pattern_messages([{'role': 'assistant', 'content': 'policy'}], True) == []


def test_meta_defaults_to_latest_message():
    meta = RouterModelMeta(routes=[{'model_id': 'attendance'}])
    assert meta.patterns_latest_message is True
