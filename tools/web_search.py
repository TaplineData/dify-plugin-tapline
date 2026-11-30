from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tapline_api import TaplineApiError, fetch_tapline_json

RESULT_FIELDS = ("title", "url", "description", "published_at", "age_label")


class WebSearchTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        query = (tool_parameters.get("query") or "").strip()
        if not query:
            yield self.create_text_message("Please provide a search query.")
            return

        params = {
            "query": query,
            "country": tool_parameters.get("country") or "us",
            "freshness": tool_parameters.get("freshness") or "any",
            "safe_search": tool_parameters.get("safe_search") or "moderate",
        }
        try:
            page = fetch_tapline_json(
                "/v1/brave-search/search", params, self.runtime.credentials["tapline_api_key"], timeout=30
            )
        except TaplineApiError as e:
            yield self.create_text_message(str(e))
            return

        results = [select_result_fields(result) for result in page.get("results") or []]
        if not results:
            yield self.create_text_message(f"No results found for {query!r}.")
            return

        yield self.create_json_message({"results": results})
        yield self.create_text_message(format_results_digest(query, results))


def select_result_fields(result: dict[str, Any]) -> dict[str, Any]:
    return {field: result.get(field) for field in RESULT_FIELDS}


def format_results_digest(query: str, results: list[dict[str, Any]]) -> str:
    lines = [f"Search results for {query!r}:", ""]
    for position, result in enumerate(results, start=1):
        lines.append(f"{position}. {result['title'] or result['url']}")
        lines.append(f"   {result['url']}")
        published = result["published_at"] or result["age_label"]
        if published:
            lines.append(f"   published: {published}")
        if result["description"]:
            lines.append(f"   {result['description']}")
        lines.append("")
    return "\n".join(lines).rstrip()
