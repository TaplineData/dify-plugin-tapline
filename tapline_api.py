from typing import Any

import requests

API_BASE_URL = "https://api.tapline.sh"
USER_AGENT = "tapline-dify-plugin/0.1.0"


class TaplineApiError(RuntimeError):
    """A Tapline API or transport error with a message safe to show the user."""


def fetch_tapline_json(path: str, params: dict[str, Any], api_key: str, timeout: float) -> dict[str, Any]:
    """GET a Tapline API path and return the decoded JSON body."""
    try:
        response = requests.get(
            f"{API_BASE_URL}{path}",
            params=params,
            headers={"X-API-Key": api_key, "User-Agent": USER_AGENT},
            timeout=timeout,
        )
    except requests.RequestException as e:
        raise TaplineApiError(f"Could not reach the Tapline API: {type(e).__name__}") from e
    if not response.ok:
        raise TaplineApiError(build_error_message(response))
    return response.json()


def build_error_message(response: requests.Response) -> str:
    try:
        body = response.json()
    except ValueError:
        body = {}
    details = [detail["msg"] for detail in body.get("details") or [] if detail.get("msg")]
    message = " ".join([body.get("message") or "", *details]).strip()
    label = f"Tapline API error ({response.status_code})"
    return f"{label}: {message}" if message else label
