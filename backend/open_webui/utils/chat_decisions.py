# CUSTOM: Chat completions as a router model's Decisions API.
# Gateways such as Spark (spark.karix.ai) serve models like gpt-6-luna only at {base}/chat/completions.
# When a router model's Decisions API format is "chat", its conditions are sent there as one prompt,
# the model answers with a JSON object of probabilities, and the answers are returned in Decisions form.
import math
import re

import aiohttp
from open_webui.env import AIOHTTP_CLIENT_SESSION_SSL
from open_webui.utils.json_codec import JSONCodec
from open_webui.utils.tool_search import ToolSearchError

CHAT_DECISIONS_SYSTEM_PROMPT = (
    'You score conditions for a chat router. For each condition, estimate the probability (0 to 1) that it '
    'is true for the input. Reply with only a JSON object that maps each condition name to its probability, '
    'for example {"route_0": 0.1}.'
)
# Room for models that reason before answering; the answer itself is a few dozen tokens.
CHAT_DECISIONS_MAX_TOKENS = 400


def to_chat_payload(decisions_payload: dict) -> dict:
    """OpenAI Decisions predicate request -> chat completions request."""
    conditions = '\n\n'.join(
        f'{question["name"]}: {question["instructions"]}' for question in decisions_payload['questions']
    )
    return {
        'model': decisions_payload['model'],
        'max_completion_tokens': CHAT_DECISIONS_MAX_TOKENS,
        'messages': [
            {'role': 'system', 'content': CHAT_DECISIONS_SYSTEM_PROMPT},
            {
                'role': 'user',
                'content': f'<input>\n{decisions_payload["input"]}\n</input>\n\nConditions:\n{conditions}',
            },
        ],
    }


def from_chat_response(response: dict, names: list[str]) -> dict:
    """Chat completion with a JSON object of probabilities -> OpenAI Decisions predicate answers.

    A condition the model leaves out scores 0; anything that is not a probability is an error,
    so the router falls back to its default route.
    """
    try:
        content = response['choices'][0]['message']['content'] or ''
    except (KeyError, IndexError, TypeError):
        raise ToolSearchError('Chat Decisions API returned no message.')
    match = re.search(r'\{.*\}', content, re.DOTALL)
    try:
        values = JSONCodec.loads(match.group(0)) if match else None
    except ValueError:
        values = None
    if not isinstance(values, dict):
        raise ToolSearchError('Chat Decisions API did not answer with a JSON object.')
    answers = []
    for name in names:
        probability = values.get(name, 0)
        if type(probability) not in (int, float) or not math.isfinite(probability) or not 0 <= probability <= 1:
            raise ToolSearchError('Chat Decisions API returned an invalid probability.')
        answers.append({'name': name, 'type': 'predicate', 'probability': float(probability)})
    return {'answers': answers}


async def post_chat_decisions(decisions_payload: dict, base_url: str, api_key: str) -> dict:
    """Send a Decisions request to {base_url}/chat/completions and return it in Decisions form."""
    from open_webui.utils.session_pool import get_session

    session = await get_session()
    headers = {'Content-Type': 'application/json'}
    if api_key:
        headers['Authorization'] = f'Bearer {api_key}'
    async with session.post(
        f'{base_url.rstrip("/")}/chat/completions',
        json=to_chat_payload(decisions_payload),
        headers=headers,
        timeout=aiohttp.ClientTimeout(total=15),
        ssl=AIOHTTP_CLIENT_SESSION_SSL,
        allow_redirects=False,
    ) as response:
        if response.status != 200:
            raise ToolSearchError(f'Chat Decisions API request failed: HTTP {response.status}')
        names = [question['name'] for question in decisions_payload['questions']]
        return from_chat_response(await response.json(loads=JSONCodec.loads), names)
