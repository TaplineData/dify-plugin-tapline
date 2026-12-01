from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
import requests
import yaml

from tapline_api import USER_AGENT, TaplineApiError, fetch_tapline_json
from tools.web_search import (
    WebSearchTool,
    format_results_digest,
    select_result_fields,
)

SAMPLE_RESULT = {
    "title": "Dify Marketplace",
    "url": "https://marketplace.dify.ai/",
    "description": "Build with plugins from the Dify Marketplace.",
    "published_at": None,
    "age_label": "2 days ago",
    "site": {"hostname": "marketplace.dify.ai"},
}


def build_response(status_code: int, body: dict) -> MagicMock:
    response = MagicMock(spec=requests.Response)
    response.status_code = status_code
    response.ok = status_code < 400
    response.json.return_value = body
    return response


def test_fetch_sends_key_header_and_params():
    with patch("tapline_api.requests.get", return_value=build_response(200, {"results": []})) as get:
        fetch_tapline_json("/v1/brave-search/search", {"query": "dify"}, "test-key", timeout=30)

    get.assert_called_once_with(
        "https://api.tapline.sh/v1/brave-search/search",
        params={"query": "dify"},
        headers={"X-API-Key": "test-key", "User-Agent": "tapline-dify-plugin/0.1.0"},
        timeout=30,
    )


def test_fetch_raises_with_api_message_on_error_status():
    body = {"code": "unauthenticated", "message": "API key is invalid."}
    with (
        patch("tapline_api.requests.get", return_value=build_response(401, body)),
        pytest.raises(TaplineApiError, match=r"Tapline API error \(401\): API key is invalid\."),
    ):
        fetch_tapline_json("/v1/account/credits", {}, "bad-key", timeout=15)


def test_fetch_wraps_transport_error_without_key():
    with (
        patch("tapline_api.requests.get", side_effect=requests.ConnectionError("test-key leaked?")),
        pytest.raises(TaplineApiError) as raised,
    ):
        fetch_tapline_json("/v1/account/credits", {}, "test-key", timeout=15)

    assert "test-key" not in str(raised.value)


def test_select_result_fields_keeps_only_documented_fields():
    assert select_result_fields(SAMPLE_RESULT) == {
        "title": "Dify Marketplace",
        "url": "https://marketplace.dify.ai/",
        "description": "Build with plugins from the Dify Marketplace.",
        "published_at": None,
        "age_label": "2 days ago",
    }


def test_format_results_digest_numbers_results():
    digest = format_results_digest("dify", [select_result_fields(SAMPLE_RESULT)])

    assert digest == (
        "Search results for 'dify':\n\n"
        "1. Dify Marketplace\n"
        "   https://marketplace.dify.ai/\n"
        "   published: 2 days ago\n"
        "   Build with plugins from the Dify Marketplace."
    )


def test_invoke_sends_defaults_and_yields_json_then_text(build_tool):
    with patch("tools.web_search.fetch_tapline_json", return_value={"results": [SAMPLE_RESULT]}) as fetch:
        messages = list(build_tool(WebSearchTool)._invoke({"query": " dify "}))

    fetch.assert_called_once_with(
        "/v1/brave-search/search",
        {"query": "dify", "country": "us", "freshness": "any", "safe_search": "moderate"},
        "test-key",
        timeout=30,
    )
    assert messages[0] == ("json", {"results": [select_result_fields(SAMPLE_RESULT)]})
    assert messages[1][0] == "text"


def test_invoke_reports_api_error_as_text(build_tool):
    with patch("tools.web_search.fetch_tapline_json", side_effect=TaplineApiError("Tapline API error (402)")):
        messages = list(build_tool(WebSearchTool)._invoke({"query": "dify"}))

    assert messages == [("text", "Tapline API error (402)")]


def test_invoke_rejects_blank_query_without_calling_api(build_tool):
    with patch("tools.web_search.fetch_tapline_json") as fetch:
        messages = list(build_tool(WebSearchTool)._invoke({"query": "   "}))

    fetch.assert_not_called()
    assert messages == [("text", "Please provide a search query.")]


def test_invoke_reports_no_results(build_tool):
    with patch("tools.web_search.fetch_tapline_json", return_value={"results": []}):
        messages = list(build_tool(WebSearchTool)._invoke({"query": "zzzz"}))

    assert messages == [("text", "No results found for 'zzzz'.")]


def test_fetch_error_message_includes_validation_details():
    body = {
        "code": "invalid_request",
        "message": "Request validation failed.",
        "details": [{"loc": ["query", "username"], "msg": "This route takes only these query parameters: handle"}],
    }
    with (
        patch("tapline_api.requests.get", return_value=build_response(422, body)),
        pytest.raises(TaplineApiError) as raised,
    ):
        fetch_tapline_json("/v1/tiktok/profile", {"username": "nasa"}, "test-key", timeout=60)

    assert str(raised.value) == (
        "Tapline API error (422): Request validation failed. This route takes only these query parameters: handle"
    )


def test_user_agent_matches_manifest_version():
    manifest = yaml.safe_load(Path(__file__).parents[1].joinpath("manifest.yaml").read_text())

    assert USER_AGENT == f"tapline-dify-plugin/{manifest['version']}"
