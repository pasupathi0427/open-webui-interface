"""CUSTOM: OAuth group names are trimmed before group sync (see `_normalize_oauth_groups`).

Run: cd backend && uv run --with pytest python -m pytest scripts/tests/test_oauth_group_names.py -q
"""

import asyncio
from types import SimpleNamespace

import pytest

from open_webui.utils import oauth
from open_webui.utils.oauth import OAuthManager, _normalize_oauth_groups


@pytest.mark.parametrize(
    'claim, expected',
    [
        ('Technical Support ', ['Technical Support']),
        ('  Technical Support', ['Technical Support']),
        ('Sales;  Technical Support ;', ['Sales', 'Technical Support']),
        (['Sales ', 'Sales', ' ', ''], ['Sales']),
        ('', []),
        ('   ', []),
        (None, []),
        (42, []),
    ],
)
def test_normalize_oauth_groups(claim, expected):
    assert _normalize_oauth_groups(claim) == expected


def test_trailing_space_joins_existing_group_and_leaves_duplicate(monkeypatch):
    groups = {
        'g-main': SimpleNamespace(id='g-main', name='Technical Support', description='', permissions={}),
        'g-dup': SimpleNamespace(id='g-dup', name='Technical Support ', description='', permissions={}),
    }
    members = {'g-dup': {'u1'}, 'g-main': set()}
    created = []

    async def get_groups_by_member_id(user_id, db=None):
        return [g for gid, g in groups.items() if user_id in members[gid]]

    async def get_all_groups(db=None):
        return list(groups.values())

    async def insert_new_group(creator_id, form, db=None):
        created.append(form.name)

    async def remove_users_from_group(group_id, user_ids, db=None):
        members[group_id] -= set(user_ids)
        return True

    async def add_users_to_group(group_id, user_ids, db=None):
        members[group_id] |= set(user_ids)
        return True

    async def noop(*args, **kwargs):
        return None

    async def runtime_config():
        return SimpleNamespace(
            OAUTH_GROUPS_CLAIM='department',
            OAUTH_BLOCKED_GROUPS='[]',
            ENABLE_OAUTH_GROUP_CREATION=True,
            OAUTH_GROUP_DEFAULT_SHARE='members',
        )

    monkeypatch.setattr(oauth, 'get_oauth_runtime_config', runtime_config)
    monkeypatch.setattr(oauth, 'publish_event', noop)
    monkeypatch.setattr(oauth.Users, 'get_super_admin_user', noop)
    for name, fn in {
        'get_groups_by_member_id': get_groups_by_member_id,
        'get_all_groups': get_all_groups,
        'insert_new_group': insert_new_group,
        'remove_users_from_group': remove_users_from_group,
        'add_users_to_group': add_users_to_group,
        'update_group_by_id': noop,
    }.items():
        monkeypatch.setattr(oauth.Groups, name, fn)

    manager = OAuthManager.__new__(OAuthManager)
    asyncio.run(
        manager.update_user_groups(
            request=None,
            user=SimpleNamespace(id='u1'),
            user_data={'department': 'Technical Support '},
            default_permissions={},
        )
    )

    assert created == []  # no new duplicate group
    assert members['g-main'] == {'u1'}  # joins the existing group
    assert members['g-dup'] == set()  # leaves the space-suffixed duplicate
