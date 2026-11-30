import re
from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tapline_api import TaplineApiError, fetch_tapline_json

VIDEO_ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")
VIDEO_URL_RE = re.compile(
    r"^https?://(?:www\.|m\.|music\.)?(?:youtube\.com/(?:watch\?(?:.*&)?v=|shorts/|embed/|live/)|youtu\.be/)"
    r"([A-Za-z0-9_-]{11})(?:[?&#/].*)?$"
)


class YoutubeTranscriptTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        video_id = find_video_id((tool_parameters.get("video") or "").strip())
        if not video_id:
            yield self.create_text_message("Please provide a YouTube video ID or a YouTube video URL.")
            return

        params = {"subtitle_format": "txt", "fallback_languages": "*"}
        language = (tool_parameters.get("language") or "").strip()
        if language:
            params["language"] = language
        try:
            subtitles = fetch_tapline_json(
                f"/v1/youtube/videos/{video_id}/subtitles",
                params,
                self.runtime.credentials["tapline_api_key"],
                timeout=60,
            )
        except TaplineApiError as e:
            yield self.create_text_message(str(e))
            return

        yield self.create_json_message(
            {
                "video_id": video_id,
                "transcript": subtitles["transcript"],
                "language": subtitles["language"],
                "is_auto_generated": subtitles["is_auto_generated"],
            }
        )
        yield self.create_text_message(subtitles["transcript"])


def find_video_id(video: str) -> str | None:
    if VIDEO_ID_RE.match(video):
        return video
    match = VIDEO_URL_RE.match(video)
    return match.group(1) if match else None
