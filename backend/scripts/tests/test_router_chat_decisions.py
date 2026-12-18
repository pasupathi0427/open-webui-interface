"""CUSTOM: Chat completions as a router model's Decisions API (see `open_webui/utils/chat_decisions.py`).

Run: cd backend && DATABASE_URL=sqlite:///<scratch>/t.db uv run --with pytest \\
     python -m pytest scripts/tests/test_router_chat_decisions.py -q
Live check against a chat gateway (the key file holds one line, NAME=<key>; the key is never printed):
     CHAT_DECISIONS_TEST_URL=https://spark.karix.ai/v1 CHAT_DECISIONS_TEST_MODEL=gpt-6-luna \\
     CHAT_DECISIONS_TEST_KEY_FILE=~/.secrets/luna.env ... (same command)
"""

import asyncio
import os

import pytest
from aiohttp import web
from open_webui.routers.configs import RouterModelDecisionsConfig
from open_webui.utils import router_models
from open_webui.utils.chat_decisions import (
    CHAT_DECISIONS_SYSTEM_PROMPT,
    from_chat_response,
    post_chat_decisions,
    to_chat_payload,
)
from open_webui.utils.session_pool import close_session
from open_webui.utils.tool_search import ToolSearchError, parse_decision_scores

DECISIONS_PAYLOAD = {
    'model': 'gpt-6-luna',
    'input': 'USER: log 4 hours on AI-196',
    'questions': [
        {'type': 'predicate', 'name': 'route_0', 'instructions': 'Condition:\nAttendance?'},
        {'type': 'predicate', 'name': 'route_1', 'instructions': 'Condition:\nJira?'},
    ],
}
NAMES = ['route_0', 'route_1']


def chat_reply(content):
    return {'choices': [{'index': 0, 'message': {'role': 'assistant', 'content': content}}]}


def test_request_translation():
    payload = to_chat_payload(DECISIONS_PAYLOAD)
    assert payload['model'] == 'gpt-6-luna'
    assert 'temperature' not in payload  # gpt-6-luna rejects it
    assert payload['messages'][0] == {'role': 'system', 'content': CHAT_DECISIONS_SYSTEM_PROMPT}
    assert payload['messages'][1] == {
        'role': 'user',
        'content': '<input>\nUSER: log 4 hours on AI-196\n</input>\n\nConditions:\n'
        'route_0: Condition:\nAttendance?\n\nroute_1: Condition:\nJira?',
    }


@pytest.mark.parametrize(
    'content',
    [
        '{"route_0": 0.02, "route_1": 0.97}',
        '```json\n{"route_0": 0.02, "route_1": 0.97}\n```',
        'Scores: {"route_0": 0.02, "route_1": 0.97}',
    ],
)
def test_response_translation(content):
    answers = from_chat_response(chat_reply(content), NAMES)
    assert parse_decision_scores(answers, set(NAMES)) == {'route_0': 0.02, 'route_1': 0.97}


def test_missing_condition_scores_zero():
    answers = from_chat_response(chat_reply('{"route_1": 1}'), NAMES)
    assert parse_decision_scores(answers, set(NAMES)) == {'route_0': 0.0, 'route_1': 1.0}


@pytest.mark.parametrize(
    'response',
    [
        chat_reply('{"route_0": 1.5, "route_1": 0}'),
        chat_reply('{"route_0": "high", "route_1": 0}'),
        chat_reply('{"route_0": true, "route_1": 0}'),
        chat_reply('route_0 is likely'),
        chat_reply('{"route_0": 0.5,'),
        chat_reply('[0.1, 0.9]'),
        chat_reply(None),
        {'choices': []},
        {'error': {'message': 'upstream error'}},
    ],
)
def test_bad_responses_are_errors(response):
    with pytest.raises(ToolSearchError):
        from_chat_response(response, NAMES)


@pytest.mark.parametrize(
    'decisions_extra, expected',
    [
        ({'api_format': 'chat'}, 'chat'),
        ({'api_format': 'systemone'}, 'systemone'),
        ({'api_format': 'decisions'}, 'decisions'),
        ({}, 'decisions'),
        ({'use_systemone_proxy': True}, 'systemone'),  # saved before api_format existed
        ({'api_format': 'chat', 'use_systemone_proxy': True}, 'chat'),
    ],
)
def test_router_picks_client_by_api_format(monkeypatch, decisions_extra, expected):
    calls = []

    def fake_post(kind):
        async def post(payload, base_url, api_key):
            calls.append((kind, payload['model'], base_url, api_key))
            return {'answers': [{'name': 'route_0', 'type': 'predicate', 'probability': 0.7}]}

        return post

    async def fake_render(template, messages, user):
        return 'rendered'

    monkeypatch.setattr(router_models, 'post_chat_decisions', fake_post('chat'))
    monkeypatch.setattr(router_models, 'post_systemone', fake_post('systemone'))
    monkeypatch.setattr(router_models, 'post_decisions', fake_post('decisions'))
    monkeypatch.setattr(router_models, 'render_template', fake_render)

    decisions = {'api_base_url': 'https://spark/v1', 'model': 'gpt-6-luna', 'api_key': 'k', **decisions_extra}
    scores = asyncio.run(
        router_models.score_routes_with_decisions(None, decisions, {'route_0': {'condition': 'Jira?'}}, [], None)
    )
    assert scores == {'route_0': 0.7}
    assert calls == [(expected, 'gpt-6-luna', 'https://spark/v1', 'k')]


@pytest.mark.parametrize(
    'saved, expected',
    [
        ({}, 'decisions'),
        ({'use_systemone_proxy': True}, 'systemone'),
        ({'use_systemone_proxy': False}, 'decisions'),
        ({'api_format': 'chat', 'use_systemone_proxy': True}, 'chat'),
    ],
)
def test_settings_api_format(saved, expected):
    config = RouterModelDecisionsConfig(**saved)
    assert config.api_format == expected
    assert 'use_systemone_proxy' not in config.model_dump()


def test_settings_reject_unknown_api_format():
    with pytest.raises(ValueError):
        RouterModelDecisionsConfig(api_format='grpc')


def run_with_stub_server(status, body, payload=DECISIONS_PAYLOAD, api_key='secret'):
    """POST through post_chat_decisions to a local stub; returns (result or error, request seen by the stub)."""
    seen = {}

    async def handler(request):
        seen['path'] = request.path
        seen['auth'] = request.headers.get('Authorization')
        seen['json'] = await request.json()
        return web.json_response(body, status=status)

    async def main():
        app = web.Application()
        app.router.add_post('/v1/chat/completions', handler)
        runner = web.AppRunner(app)
        await runner.setup()
        site = web.TCPSite(runner, '127.0.0.1', 0)
        await site.start()
        port = site._server.sockets[0].getsockname()[1]
        try:
            return await post_chat_decisions(payload, f'http://127.0.0.1:{port}/v1/', api_key)
        except ToolSearchError as e:
            return e
        finally:
            await close_session()  # the shared session belongs to this event loop
            await runner.cleanup()

    return asyncio.run(main()), seen


def test_post_chat_decisions_over_http():
    result, seen = run_with_stub_server(200, chat_reply('{"route_0": 0.1, "route_1": 0.9}'))
    assert seen['path'] == '/v1/chat/completions'
    assert seen['auth'] == 'Bearer secret'
    assert seen['json'] == to_chat_payload(DECISIONS_PAYLOAD)
    assert parse_decision_scores(result, set(NAMES)) == {'route_0': 0.1, 'route_1': 0.9}


def test_post_chat_decisions_http_error():
    result, _ = run_with_stub_server(400, {'error': {'message': 'temperature not supported'}})
    assert isinstance(result, ToolSearchError)
    assert 'HTTP 400' in str(result)


@pytest.mark.skipif(
    not os.getenv('CHAT_DECISIONS_TEST_URL'), reason='set CHAT_DECISIONS_TEST_URL to a live chat gateway'
)
def test_live_chat_gateway():
    key = ''
    key_file = os.getenv('CHAT_DECISIONS_TEST_KEY_FILE')
    if key_file:
        with open(os.path.expanduser(key_file), encoding='utf-8-sig') as f:
            key = next(line.split('=', 1)[1].strip().strip('"\'') for line in f if '=' in line)
    payload = {**DECISIONS_PAYLOAD, 'model': os.getenv('CHAT_DECISIONS_TEST_MODEL', 'gpt-6-luna')}
    payload['questions'] = [
        {
            'type': 'predicate',
            'name': 'route_0',
            'instructions': 'Condition:\nIs the user asking about their attendance?',
        },
        {
            'type': 'predicate',
            'name': 'route_1',
            'instructions': 'Condition:\nIs the user asking to log time on a Jira ticket?',
        },
    ]

    async def main():
        try:
            return await post_chat_decisions(payload, os.environ['CHAT_DECISIONS_TEST_URL'], key)
        finally:
            await close_session()

    response = asyncio.run(main())
    scores = parse_decision_scores(response, set(NAMES))
    assert scores['route_1'] > scores['route_0']
