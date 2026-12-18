"""CUSTOM: automations "Notify me" + removing a read Inbox item.

Run: cd backend && DATABASE_URL=sqlite:///<scratch>/t.db uv run --with pytest python -m pytest scripts/tests/test_automation_notify.py -q
"""

import asyncio
from uuid import uuid4

import pytest
from fastapi import HTTPException
from sqlalchemy import select

from open_webui.internal.db import get_async_db_context
from open_webui.models.automations import AutomationData, AutomationForm, AutomationRuns, Automations
from open_webui.models.config import Config
from open_webui.models.notifications import Notification
from open_webui.models.users import Users
from open_webui.routers.notifications import read_inbox_item, remove_inbox_item
from open_webui.routers.notifications import inbox_page
from open_webui.utils.automations import _result_preview


def run(coro):
    return asyncio.run(coro)


async def _user(name):
    return await Users.insert_new_user(str(uuid4()), name, f'{uuid4().hex[:8]}@test.local', role='user')


async def _automation(owner, notify):
    form = AutomationForm(
        name='Daily summary',
        data=AutomationData(action={'type': 'prompt', 'prompt': 'p', 'model_id': 'm'}, notify=notify),
    )
    return await Automations.insert(owner.id, form, next_run_at=0)


async def _items(user):
    async with get_async_db_context() as db:
        return (await inbox_page(user, db=db))['items']


@pytest.fixture(autouse=True)
def enabled():
    # Automation owners have the Automations feature; the Inbox shows automation items only to them.
    permissions = run(Config.get('user.permissions')) or {}
    permissions = {**permissions, 'features': {**(permissions.get('features') or {}), 'automations': True}}
    run(Config.upsert({'notifications.enable': True, 'automations.enable': True, 'user.permissions': permissions}))


def test_notify_on_adds_one_inbox_item_with_preview_and_chat_link():
    async def go():
        owner = await _user('Owner')
        other = await _user('Other')
        automation = await _automation(owner, notify=True)
        await AutomationRuns.insert(
            automation.id, 'success', chat_id='chat-1', result={'message': 'Sales up 8% across 3 regions.'}
        )
        items = await _items(owner)
        assert len(items) == 1
        item = items[0]
        assert item['event_type'] == 'automation.run_completed'
        assert item['title'] == 'Daily summary'
        assert item['data']['message'] == 'Sales up 8% across 3 regions.'
        assert item['data']['chat_id'] == 'chat-1'
        assert await _items(other) == []  # owner only

    run(go())


def test_notify_off_adds_nothing():
    async def go():
        owner = await _user('Owner')
        automation = await _automation(owner, notify=False)
        await AutomationRuns.insert(automation.id, 'success', chat_id='c', result={'message': 'x'})
        assert await _items(owner) == []

    run(go())


def test_channel_run_links_the_channel_message():
    async def go():
        owner = await _user('Owner')
        automation = await _automation(owner, notify=True)
        await AutomationRuns.insert(
            automation.id,
            'success',
            chat_id='channel:ch-1',
            result={'message': 'Posted.', 'channel_id': 'ch-1', 'message_id': 'm-1'},
        )
        data = (await _items(owner))[0]['data']
        assert (data['message'], data['channel_id'], data['message_id']) == ('Posted.', 'ch-1', 'm-1')
        assert not data.get('chat_id')  # 'channel:…' is not a chat; the Inbox opens the channel instead

    run(go())


def test_failed_run_unchanged_and_not_doubled():
    async def go():
        owner = await _user('Owner')
        automation = await _automation(owner, notify=True)
        await AutomationRuns.insert(automation.id, 'error', error='boom')
        items = await _items(owner)
        assert [i['event_type'] for i in items] == ['automation.run_failed']

    run(go())


def test_remove_only_own_item():
    async def go():
        owner = await _user('Owner')
        other = await _user('Other')
        automation = await _automation(owner, notify=True)
        await AutomationRuns.insert(automation.id, 'success', chat_id='c', result={'message': 'done'})
        item_id = (await _items(owner))[0]['id']
        async with get_async_db_context() as db:
            await read_inbox_item(item_id, user=owner, db=db)
        async with get_async_db_context() as db:
            with pytest.raises(HTTPException) as e:
                await remove_inbox_item(item_id, user=other, db=db)  # not theirs
            assert e.value.status_code == 404
        async with get_async_db_context() as db:
            assert (await remove_inbox_item(item_id, user=owner, db=db)) == {'status': True}
        async with get_async_db_context() as db:
            assert (await db.scalar(select(Notification).where(Notification.id == item_id))) is None

    run(go())


def test_result_preview_is_short_plain_text():
    text = '<details type="reasoning">thinking…</details>\n# Report\n**Sales** up [8%](http://x) today.\n' + 'a' * 400
    out = _result_preview(text)
    assert out.startswith('Report\nSales up 8% today.\n')
    assert len(out) == 300 and out.endswith('…')
    bullets = 'No punch today.\n\n- **Shift**: GS – 09:00 to 21:00\n* **Today**: no punch-in\n1. third'
    assert _result_preview(bullets) == 'No punch today.\n• Shift: GS – 09:00 to 21:00\n• Today: no punch-in\n• third'
    assert _result_preview('') == 'The run finished.'
    assert _result_preview('<details>only thoughts</details>') == 'The run finished.'
