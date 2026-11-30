from unittest.mock import patch

from tapline_api import TaplineApiError
from tools.google_maps_search import (
    GoogleMapsSearchTool,
    format_places_digest,
    select_place_fields,
)

PLACE = {
    "name": "Cafe One",
    "address": "1 Main St, Austin, TX",
    "phone": {"number": "+15125550100", "international": "+1 512-555-0100"},
    "website": {"url": "https://cafe.example", "domain": "cafe.example"},
    "rating": 4.5,
    "review_count": 120,
    "url": "https://maps.google.com/?cid=1",
    "hours": [],
}
SELECTED = {
    "name": "Cafe One",
    "address": "1 Main St, Austin, TX",
    "phone": "+1 512-555-0100",
    "website": "https://cafe.example",
    "rating": 4.5,
    "review_count": 120,
    "url": "https://maps.google.com/?cid=1",
}


def test_select_place_fields_flattens_phone_and_website():
    assert select_place_fields(PLACE) == SELECTED


def test_select_place_fields_handles_missing_phone_and_website():
    place = {**PLACE, "phone": None, "website": None}

    assert select_place_fields(place)["phone"] is None
    assert select_place_fields(place)["website"] is None


def test_format_places_digest_lists_fields():
    assert format_places_digest("coffee", [SELECTED]) == (
        "Google Maps places for 'coffee':\n\n"
        "1. Cafe One\n"
        "   address: 1 Main St, Austin, TX\n"
        "   phone: +1 512-555-0100\n"
        "   website: https://cafe.example\n"
        "   url: https://maps.google.com/?cid=1\n"
        "   rating: 4.5 (120 reviews)"
    )


def test_invoke_sends_query_and_limit(build_tool):
    with patch("tools.google_maps_search.fetch_tapline_json", return_value={"results": [PLACE]}) as fetch:
        messages = list(build_tool(GoogleMapsSearchTool)._invoke({"query": " coffee ", "limit": 5.0}))

    fetch.assert_called_once_with("/v1/google-maps/search", {"query": "coffee", "limit": 5}, "test-key", timeout=60)
    assert messages[0] == ("json", {"places": [SELECTED]})


def test_invoke_defaults_limit_to_20(build_tool):
    with patch("tools.google_maps_search.fetch_tapline_json", return_value={"results": [PLACE]}) as fetch:
        list(build_tool(GoogleMapsSearchTool)._invoke({"query": "coffee"}))

    assert fetch.call_args.args[1] == {"query": "coffee", "limit": 20}


def test_invoke_reports_no_places_and_errors(build_tool):
    with patch("tools.google_maps_search.fetch_tapline_json", return_value={"results": []}):
        assert list(build_tool(GoogleMapsSearchTool)._invoke({"query": "zzzz"})) == [
            ("text", "No places found for 'zzzz'.")
        ]
    with patch("tools.google_maps_search.fetch_tapline_json", side_effect=TaplineApiError("Tapline API error (402)")):
        assert list(build_tool(GoogleMapsSearchTool)._invoke({"query": "coffee"})) == [
            ("text", "Tapline API error (402)")
        ]
