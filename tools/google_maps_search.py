from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tapline_api import TaplineApiError, fetch_tapline_json


class GoogleMapsSearchTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        query = (tool_parameters.get("query") or "").strip()
        if not query:
            yield self.create_text_message("Please provide a search query.")
            return

        params = {"query": query, "limit": int(tool_parameters.get("limit") or 20)}
        try:
            page = fetch_tapline_json(
                "/v1/google-maps/search", params, self.runtime.credentials["tapline_api_key"], timeout=60
            )
        except TaplineApiError as e:
            yield self.create_text_message(str(e))
            return

        places = [select_place_fields(place) for place in page.get("results") or []]
        if not places:
            yield self.create_text_message(f"No places found for {query!r}.")
            return

        yield self.create_json_message({"places": places})
        yield self.create_text_message(format_places_digest(query, places))


def select_place_fields(place: dict[str, Any]) -> dict[str, Any]:
    phone = place.get("phone") or {}
    website = place.get("website") or {}
    return {
        "name": place.get("name"),
        "address": place.get("address"),
        "phone": phone.get("international") or phone.get("number"),
        "website": website.get("url"),
        "rating": place.get("rating"),
        "review_count": place.get("review_count"),
        "url": place.get("url"),
    }


def format_places_digest(query: str, places: list[dict[str, Any]]) -> str:
    lines = [f"Google Maps places for {query!r}:", ""]
    for position, place in enumerate(places, start=1):
        lines.append(f"{position}. {place['name']}")
        for label in ("address", "phone", "website", "url"):
            if place[label]:
                lines.append(f"   {label}: {place[label]}")
        if place["rating"] is not None:
            lines.append(f"   rating: {place['rating']} ({place['review_count'] or 0} reviews)")
        lines.append("")
    return "\n".join(lines).rstrip()
