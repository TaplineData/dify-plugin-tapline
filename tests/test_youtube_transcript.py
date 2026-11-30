from unittest.mock import patch

import pytest

from tapline_api import TaplineApiError
from tools.youtube_transcript import YoutubeTranscriptTool, find_video_id

SUBTITLES = {
    "transcript": "hello\nworld",
    "language": "en",
    "track_id": "t1",
    "is_auto_generated": False,
    "metadata": {},
    "available_languages": {},
}


@pytest.mark.parametrize(
    "video",
    [
        "dQw4w9WgXcQ",
        "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        "https://www.youtube.com/watch?feature=share&v=dQw4w9WgXcQ&t=10s",
        "https://youtu.be/dQw4w9WgXcQ?si=abc",
        "https://youtube.com/shorts/dQw4w9WgXcQ",
        "https://www.youtube.com/embed/dQw4w9WgXcQ",
        "https://m.youtube.com/live/dQw4w9WgXcQ",
    ],
)
def test_find_video_id_accepts_id_and_urls(video):
    assert find_video_id(video) == "dQw4w9WgXcQ"


@pytest.mark.parametrize(
    "video", ["", "short", "https://example.com/watch?v=dQw4w9WgXcQ", "../../account/credits", "dQw4w9WgXcQ/../x"]
)
def test_find_video_id_refuses_other_input(video):
    assert find_video_id(video) is None


def test_invoke_requests_txt_with_fallback_and_returns_fields(build_tool):
    with patch("tools.youtube_transcript.fetch_tapline_json", return_value=SUBTITLES) as fetch:
        messages = list(build_tool(YoutubeTranscriptTool)._invoke({"video": "https://youtu.be/dQw4w9WgXcQ"}))

    fetch.assert_called_once_with(
        "/v1/youtube/videos/dQw4w9WgXcQ/subtitles",
        {"subtitle_format": "txt", "fallback_languages": "*"},
        "test-key",
        timeout=60,
    )
    assert messages == [
        (
            "json",
            {"video_id": "dQw4w9WgXcQ", "transcript": "hello\nworld", "language": "en", "is_auto_generated": False},
        ),
        ("text", "hello\nworld"),
    ]


def test_invoke_sends_language_when_given(build_tool):
    with patch("tools.youtube_transcript.fetch_tapline_json", return_value=SUBTITLES) as fetch:
        list(build_tool(YoutubeTranscriptTool)._invoke({"video": "dQw4w9WgXcQ", "language": "pt-BR"}))

    assert fetch.call_args.args[1] == {"subtitle_format": "txt", "fallback_languages": "*", "language": "pt-BR"}


def test_invoke_refuses_bad_video_without_calling_api(build_tool):
    with patch("tools.youtube_transcript.fetch_tapline_json") as fetch:
        messages = list(build_tool(YoutubeTranscriptTool)._invoke({"video": "not a video"}))

    fetch.assert_not_called()
    assert messages == [("text", "Please provide a YouTube video ID or a YouTube video URL.")]


def test_invoke_reports_api_error_as_text(build_tool):
    error = TaplineApiError("Tapline API error (404): No subtitles.")
    with patch("tools.youtube_transcript.fetch_tapline_json", side_effect=error):
        messages = list(build_tool(YoutubeTranscriptTool)._invoke({"video": "dQw4w9WgXcQ"}))

    assert messages == [("text", "Tapline API error (404): No subtitles.")]
