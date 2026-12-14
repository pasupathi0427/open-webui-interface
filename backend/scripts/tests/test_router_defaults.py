"""CUSTOM: a routed model brings its own default tools and toggle filters (see
`add_routed_model_defaults` in `open_webui/utils/router_models.py`, called from process_chat_payload).

Run: cd backend && DATABASE_URL=sqlite:///<scratch>/t.db uv run --with pytest python -m pytest scripts/tests/test_router_defaults.py -q
"""

import inspect

from open_webui.utils import middleware
from open_webui.utils.router_models import add_routed_model_defaults

ATTENDANCE_MODEL = {
    'id': 'attendance-manager',
    'info': {
        'meta': {
            'toolIds': ['cosec_attendance', 'time_calculator', 'server:mcp:jira'],
            'defaultFilterIds': ['context_trim'],
        }
    },
}


def test_router_request_gets_routed_model_tools_and_filters():
    form_data, metadata = {}, {}
    add_routed_model_defaults(form_data, metadata, ATTENDANCE_MODEL, tool_servers_enabled=True)
    assert form_data['tool_ids'] == ['cosec_attendance', 'time_calculator', 'server:mcp:jira']
    assert metadata['filter_ids'] == ['context_trim']


def test_user_selections_are_kept_and_not_duplicated():
    form_data = {'tool_ids': ['web_helper', 'cosec_attendance']}
    metadata = {'filter_ids': ['my_toggle']}
    add_routed_model_defaults(form_data, metadata, ATTENDANCE_MODEL, tool_servers_enabled=True)
    assert form_data['tool_ids'] == ['web_helper', 'cosec_attendance', 'time_calculator', 'server:mcp:jira']
    assert metadata['filter_ids'] == ['my_toggle', 'context_trim']


def test_tool_servers_skipped_when_disabled():
    form_data, metadata = {}, {}
    add_routed_model_defaults(form_data, metadata, ATTENDANCE_MODEL, tool_servers_enabled=False)
    assert form_data['tool_ids'] == ['cosec_attendance', 'time_calculator']


def test_model_without_defaults_changes_nothing():
    form_data, metadata = {'tool_ids': None}, {}
    add_routed_model_defaults(form_data, metadata, {'id': 'plain', 'info': {'meta': {}}}, tool_servers_enabled=True)
    assert form_data == {'tool_ids': None}
    assert metadata == {}
    add_routed_model_defaults(form_data, metadata, {'id': 'no-info'}, tool_servers_enabled=True)
    assert form_data == {'tool_ids': None}


def test_process_chat_payload_applies_defaults_only_for_chat_screen_requests():
    source = inspect.getsource(middleware.process_chat_payload)
    routing = source[source.index("if model.get('owned_by') == 'router':") : source.index('payload_tools =')]
    assert "if metadata.get('session_id'):" in routing
    assert 'add_routed_model_defaults(form_data, metadata, selected_model, ENABLE_TOOL_SERVERS)' in routing
