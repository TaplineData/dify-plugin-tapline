import json
import re
from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tapline_api import TaplineApiError, fetch_tapline_json

SUPPORTED_SERVICES = (
    "youtube",
    "tiktok",
    "instagram",
    "twitter",
    "linkedin",
    "facebook",
    "pinterest",
    "airbnb",
    "zillow",
    "indeed",
    "expedia",
    "google-maps",
    "brave-search",
    "bing",
    "duckduckgo",
    "imovelweb",
)
PATH_RE = re.compile(rf"^/v1/(?:{'|'.join(map(re.escape, SUPPORTED_SERVICES))})(?:/[A-Za-z0-9_\-.~:@,]+)*$")
MAX_TEXT_CHARS = 20000
PATH_HELP = (
    "The path must start with /v1/ and one of: "
    + ", ".join(SUPPORTED_SERVICES)
    + ". No query string. See https://tapline.sh/docs."
)


class TaplineRequestError(ValueError):
    """Tool input the plugin refuses before calling the API."""


class TaplineRequestTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        try:
            path = validate_path((tool_parameters.get("path") or "").strip())
            params = parse_query_parameters(tool_parameters.get("query_parameters") or "")
            answer = fetch_tapline_json(path, params, self.runtime.credentials["tapline_api_key"], timeout=60)
        except (TaplineRequestError, TaplineApiError) as e:
            yield self.create_text_message(str(e))
            return

        yield self.create_json_message(answer)
        yield self.create_text_message(format_answer_text(answer))


def validate_path(path: str) -> str:
    segments = path.split("/")
    if not PATH_RE.match(path) or "." in segments or ".." in segments:
        raise TaplineRequestError(f"Refused path {path!r}. {PATH_HELP}")
    return path


def parse_query_parameters(raw: str) -> dict[str, Any]:
    if not raw.strip():
        return {}
    try:
        params = json.loads(raw)
    except json.JSONDecodeError as e:
        raise TaplineRequestError(f"query_parameters must be a JSON object: {e.msg}") from e
    if not isinstance(params, dict):
        raise TaplineRequestError("query_parameters must be a JSON object.")
    return {name: encode_query_value(name, value) for name, value in params.items()}


def encode_query_value(name: str, value: Any) -> Any:
    if isinstance(value, list):
        return [encode_query_value(name, item) for item in value]
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, str | int | float):
        return value
    raise TaplineRequestError(f"query_parameters[{name!r}] must be a string, number, boolean or a list of them.")


def format_answer_text(answer: dict[str, Any]) -> str:
    text = json.dumps(answer, ensure_ascii=False)
    if len(text) <= MAX_TEXT_CHARS:
        return text
    return text[:MAX_TEXT_CHARS] + " ... (truncated; the json output has the full answer)"
