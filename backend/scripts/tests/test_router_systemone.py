"""CUSTOM: System One proxy for router models (see `open_webui/utils/systemone.py`).

Run: cd backend && DATABASE_URL=sqlite:///<scratch>/t.db uv run --with pytest python -m pytest scripts/tests/test_router_systemone.py -q
Live check against a System One server (Kev, or Verdict serving Laya):
     SYSTEMONE_TEST_URL=http://127.0.0.1:8090/v1 SYSTEMONE_TEST_MODEL=laya ... (same command)
"""

import asyncio
import os

import pytest

from open_webui.utils import router_models
from open_webui.utils.systemone import from_systemone_response, post_systemone, to_systemone_payload
from open_webui.utils.tool_search import ToolSearchError, parse_decision_scores

DECISIONS_PAYLOAD = {
    'model': 'kev-latest',
    'input': 'USER: at what time i logged in today?',
    'questions': [
        {'type': 'predicate', 'name': 'route_0', 'instructions': 'Condition:\nAttendance?'},
        {'type': 'predicate', 'name': 'route_1', 'instructions': 'Condition:\nHR policy?'},
    ],
}
NAMES = {'route_0', 'route_1'}


def test_request_translation():
    assert to_systemone_payload(DECISIONS_PAYLOAD) == {
        'model': 'kev-latest',
        'state': 'USER: at what time i logged in today?',
        'questions': {
            'route_0': {'type': 'noul', 'instructions': 'Condition:\nAttendance?'},
            'route_1': {'type': 'noul', 'instructions': 'Condition:\nHR policy?'},
        },
    }


def test_response_translation_scores():
    response = {
        'model': 'kev-latest',
        'answers': {'route_0': {'type': 'noul', 'noul': 0.93}, 'route_1': {'type': 'noul', 'noul': 0}},
        'usage': {'input_tokens': 10},
    }
    assert parse_decision_scores(from_systemone_response(response), NAMES) == {'route_0': 0.93, 'route_1': 0.0}


@pytest.mark.parametrize(
    'answers, error',
    [
        ({'route_0': {'type': 'noul', 'noul': 0.5}}, 'omitted'),
        ({'route_0': {'type': 'noul', 'noul': 1.5}, 'route_1': {'type': 'noul', 'noul': 0.1}}, 'invalid probability'),
        ({'route_0': {'type': 'noul', 'noul': '0.5'}, 'route_1': {'type': 'noul', 'noul': 0.1}}, 'invalid probability'),
        ({'route_0': {'type': 'noul'}, 'route_1': {'type': 'noul', 'noul': 0.1}}, 'invalid probability'),
        ({'route_0': {'type': 'refusal'}, 'route_1': {'type': 'noul', 'noul': 0.1}}, 'declined'),
        ({'route_0': {'type': 'choice'}, 'route_1': {'type': 'noul', 'noul': 0.1}}, 'unexpected answer type'),
        (
            {'other': {'type': 'noul', 'noul': 0.5}, 'route_1': {'type': 'noul', 'noul': 0.1}},
            'invalid tool identifiers',
        ),
    ],
)
def test_bad_answers_rejected(answers, error):
    with pytest.raises(ToolSearchError, match=error):
        parse_decision_scores(from_systemone_response({'answers': answers}), NAMES)


@pytest.mark.parametrize('response', [None, [], {'answers': []}, {'answers': None}, {'answers': {'route_0': 0.5}}])
def test_malformed_response_rejected(response):
    with pytest.raises(ToolSearchError, match='System One API returned'):
        from_systemone_response(response)


@pytest.mark.parametrize('use_proxy, expected', [(True, 'systemone'), (False, 'decisions'), (None, 'decisions')])
def test_router_picks_endpoint_by_toggle(monkeypatch, use_proxy, expected):
    calls = []

    async def fake_post(kind):
        async def post(payload, base_url, api_key):
            calls.append((kind, payload['model'], base_url, api_key))
            return {'answers': [{'name': n, 'type': 'predicate', 'probability': 0.7} for n in ('route_0',)]}

        return post

    async def fake_render(template, messages, user):
        return 'rendered'

    monkeypatch.setattr(router_models, 'post_systemone', asyncio.run(fake_post('systemone')))
    monkeypatch.setattr(router_models, 'post_decisions', asyncio.run(fake_post('decisions')))
    monkeypatch.setattr(router_models, 'render_template', fake_render)

    decisions = {'api_base_url': 'http://kev:8009/v1', 'model': 'kev-latest', 'api_key': 'k'}
    if use_proxy is not None:
        decisions['use_systemone_proxy'] = use_proxy
    scores = asyncio.run(
        router_models.score_routes_with_decisions(None, decisions, {'route_0': {'condition': 'Attendance?'}}, [], None)
    )
    assert scores == {'route_0': 0.7}
    assert calls == [(expected, 'kev-latest', 'http://kev:8009/v1', 'k')]


@pytest.mark.skipif(not os.getenv('SYSTEMONE_TEST_URL'), reason='set SYSTEMONE_TEST_URL to a live System One server')
def test_live_systemone_server():
    payload = {**DECISIONS_PAYLOAD, 'model': os.getenv('SYSTEMONE_TEST_MODEL', 'kev-latest')}
    payload['questions'] = [
        {
            'type': 'predicate',
            'name': 'route_0',
            'instructions': 'Condition:\nIs the user asking about their own attendance?',
        },
        {'type': 'predicate', 'name': 'route_1', 'instructions': 'Condition:\nIs the user asking for Python code?'},
    ]
    response = asyncio.run(post_systemone(payload, os.environ['SYSTEMONE_TEST_URL'], ''))
    scores = parse_decision_scores(response, NAMES)
    assert all(0 <= value <= 1 for value in scores.values())
