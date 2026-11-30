from unittest.mock import patch

import pytest

from tools.tapline_request import (
    MAX_TEXT_CHARS,
    TaplineRequestError,
    TaplineRequestTool,
    format_answer_text,
    parse_query_parameters,
    validate_path,
)


@pytest.mark.parametrize(
    "path",
    [
        "/v1/tiktok/profile",
        "/v1/youtube/videos/dQw4w9WgXcQ",
        "/v1/google-maps/search",
        "/v1/brave-search/search",
        "/v1/zillow/properties/12345/history",
        "/v1/twitter/user-tweets",
        "/v1/bing/search",
        "/v1/duckduckgo/search",
        "/v1/imovelweb/listings",
    ],
)
def test_validate_path_accepts_supported_services(path):
    assert validate_path(path) == path


@pytest.mark.parametrize(
    "path",
    [
        "",
        "/v1/account/credits",
        "/v1/pumpfun/coins",
        "/v1/gmgn/trending-tokens",
        "/v1/gecko-terminal/pools/search",
        "/v1/birdeye/tokens",
        "/v2/tiktok/profile",
        "v1/tiktok/profile",
        "https://api.tapline.sh/v1/tiktok/profile",
        "//evil.example/v1/tiktok/profile",
        "/v1/tiktok/profile?username=nasa",
        "/v1/tiktok/../account/credits",
        "/v1/tiktok/./profile",
        "/v1/tiktok//profile",
        "/v1/tiktok/profile#x",
        "/v1/tiktokx/profile",
        "/v1/tiktok/pro file",
        "/v1/tiktok/%2e%2e/account",
    ],
)
def test_validate_path_refuses_other_shapes(path):
    with pytest.raises(TaplineRequestError, match="Refused path"):
        validate_path(path)


def test_parse_query_parameters_encodes_values():
    raw = '{"username": "nasa", "limit": 5, "open_now": true, "ids": ["a", 2, false]}'

    assert parse_query_parameters(raw) == {"username": "nasa", "limit": 5, "open_now": "true", "ids": ["a", 2, "false"]}


def test_parse_query_parameters_allows_empty():
    assert parse_query_parameters("  ") == {}


@pytest.mark.parametrize("raw", ["not json", "[1, 2]", '{"nested": {"a": 1}}', '{"value": null}'])
def test_parse_query_parameters_refuses_other_input(raw):
    with pytest.raises(TaplineRequestError, match="query_parameters"):
        parse_query_parameters(raw)


def test_format_answer_text_cuts_long_answers():
    text = format_answer_text({"transcript": "x" * (MAX_TEXT_CHARS * 2)})

    assert len(text) < MAX_TEXT_CHARS + 100
    assert text.endswith("(truncated; the json output has the full answer)")


def test_invoke_gets_path_with_params(build_tool):
    answer = {"username": "nasa", "followers": 1}
    with patch("tools.tapline_request.fetch_tapline_json", return_value=answer) as fetch:
        messages = list(
            build_tool(TaplineRequestTool)._invoke(
                {"path": "/v1/tiktok/profile", "query_parameters": '{"username": "nasa"}'}
            )
        )

    fetch.assert_called_once_with("/v1/tiktok/profile", {"username": "nasa"}, "test-key", timeout=60)
    assert messages == [("json", answer), ("text", '{"username": "nasa", "followers": 1}')]


def test_invoke_refuses_bad_path_without_calling_api(build_tool):
    with patch("tools.tapline_request.fetch_tapline_json") as fetch:
        messages = list(build_tool(TaplineRequestTool)._invoke({"path": "/v1/account/credits"}))

    fetch.assert_not_called()
    assert messages[0][1].startswith("Refused path '/v1/account/credits'.")
