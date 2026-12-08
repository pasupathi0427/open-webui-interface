# CUSTOM: System One proxy for router models.
# Decision servers such as Kev only serve POST {base}/systemone (System One format), not the
# OpenAI Decisions format router models use. When a router model's Decisions API has
# use_systemone_proxy on, its Decisions request is sent there and the answers are translated back.
import aiohttp

from open_webui.env import AIOHTTP_CLIENT_SESSION_SSL
from open_webui.utils.json_codec import JSONCodec
from open_webui.utils.tool_search import ToolSearchError


def to_systemone_payload(decisions_payload: dict) -> dict:
    """OpenAI Decisions predicate request -> System One noul request."""
    return {
        'model': decisions_payload['model'],
        'state': decisions_payload['input'],
        'questions': {
            question['name']: {'type': 'noul', 'instructions': question['instructions']}
            for question in decisions_payload['questions']
        },
    }


def from_systemone_response(response: dict) -> dict:
    """System One noul answers -> OpenAI Decisions predicate answers.

    Values are passed through unchecked; parse_decision_scores validates names, types and probabilities.
    """
    answers = response.get('answers') if isinstance(response, dict) else None
    if not isinstance(answers, dict):
        raise ToolSearchError('System One API returned invalid answers.')
    translated = []
    for name, answer in answers.items():
        if not isinstance(answer, dict):
            raise ToolSearchError('System One API returned an invalid answer.')
        answer_type = answer.get('type', 'noul')
        if answer_type == 'noul':
            translated.append({'name': name, 'type': 'predicate', 'probability': answer.get('noul')})
        else:
            translated.append({'name': name, 'type': answer_type})
    return {'answers': translated}


async def post_systemone(decisions_payload: dict, base_url: str, api_key: str) -> dict:
    """Send a Decisions request to {base_url}/systemone and return it in Decisions form."""
    from open_webui.utils.session_pool import get_session

    session = await get_session()
    headers = {'Content-Type': 'application/json'}
    if api_key:
        headers['Authorization'] = f'Bearer {api_key}'
    async with session.post(
        f'{base_url.rstrip("/")}/systemone',
        json=to_systemone_payload(decisions_payload),
        headers=headers,
        timeout=aiohttp.ClientTimeout(total=15),
        ssl=AIOHTTP_CLIENT_SESSION_SSL,
        allow_redirects=False,
    ) as response:
        if response.status != 200:
            raise ToolSearchError(f'System One API request failed: HTTP {response.status}')
        return from_systemone_response(await response.json(loads=JSONCodec.loads))
