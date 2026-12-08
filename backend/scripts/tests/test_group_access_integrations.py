"""CUSTOM: group Access tab — tool servers from Settings › Integrations (routers/group_access.py).

Run: cd backend && DATABASE_URL=sqlite:///<scratch>/t.db uv run --with pytest python -m pytest scripts/tests/test_group_access_integrations.py -q
"""

import asyncio

import pytest

from open_webui.models.config import Config
from open_webui.routers import group_access as ga

GROUP = 'group-a'
OTHER = 'group-b'


def connection(kind, server_id, enable=True, grants=None, url='http://srv'):
    return {
        'type': kind,
        'url': url,
        'info': {'id': server_id, 'name': server_id.upper(), 'description': f'{server_id} server'},
        'config': {'enable': enable, 'access_grants': grants or []},
    }


def read(ptype, pid):
    return {'principal_type': ptype, 'principal_id': pid, 'permission': 'read'}


def run(coro):
    return asyncio.run(coro)


@pytest.fixture
def servers(monkeypatch):
    monkeypatch.setattr(ga, 'ENABLE_TOOL_SERVERS', True)
    conns = [
        connection('mcp', 'jira', grants=[read('group', OTHER), {'principal_type': 'group', 'principal_id': GROUP, 'permission': 'write'}]),
        connection('openapi', 'weather', grants=[read('user', '*')]),
        connection('mcp', 'off', enable=False, grants=[read('group', GROUP)]),
        {'type': 'openapi', 'url': 'http://noid', 'config': {'enable': True}},  # no info.id -> server:<idx>
    ]
    run(Config.upsert({'tool_server.connections': conns}))
    yield
    run(Config.upsert({'tool_server.connections': []}))


def saved():
    return run(Config.get('tool_server.connections', []))


def test_lists_only_enabled_servers_with_model_tool_ids(servers):
    items = {i['id']: i for i in run(ga._integration_tools(GROUP))}
    assert set(items) == {'server:mcp:jira', 'server:weather', 'server:3'}
    assert items['server:mcp:jira']['integration'] == 'mcp'
    assert items['server:weather']['integration'] == 'openapi'
    assert items['server:mcp:jira']['granted'] is False  # write grant / other group do not count
    assert items['server:weather']['everyone'] is True


def test_grant_adds_only_this_groups_read_entry(servers):
    changed = run(ga._save_integration_grants(GROUP, {'server:mcp:jira', 'server:weather'}))
    assert changed == {'server:mcp:jira', 'server:weather'}
    jira, weather, off, _ = saved()
    assert read('group', GROUP) in jira['config']['access_grants']
    assert read('group', OTHER) in jira['config']['access_grants']  # other group kept
    assert {'principal_type': 'group', 'principal_id': GROUP, 'permission': 'write'} in jira['config']['access_grants']
    assert read('user', '*') in weather['config']['access_grants']  # everyone kept
    assert run(ga._integration_tools(GROUP))[0]['granted'] is True
    # saving the same set again changes nothing
    assert run(ga._save_integration_grants(GROUP, {'server:mcp:jira', 'server:weather'})) == set()


def test_revoke_removes_only_this_groups_read_entry(servers):
    run(ga._save_integration_grants(GROUP, {'server:mcp:jira'}))
    changed = run(ga._save_integration_grants(GROUP, set()))
    assert changed == {'server:mcp:jira'}
    jira = saved()[0]
    assert read('group', GROUP) not in jira['config']['access_grants']
    assert read('group', OTHER) in jira['config']['access_grants']
    assert {'principal_type': 'group', 'principal_id': GROUP, 'permission': 'write'} in jira['config']['access_grants']


def test_disabled_server_is_never_changed(servers):
    # the group's read grant on the disabled server stays, even though the save does not list it
    run(ga._save_integration_grants(GROUP, set()))
    assert read('group', GROUP) in saved()[2]['config']['access_grants']
    run(ga._save_integration_grants(GROUP, {'server:mcp:off'}))
    assert saved()[2]['config']['access_grants'] == [read('group', GROUP)]


def test_tool_servers_off_lists_nothing(servers, monkeypatch):
    monkeypatch.setattr(ga, 'ENABLE_TOOL_SERVERS', False)
    assert run(ga._integration_tools(GROUP)) == []
