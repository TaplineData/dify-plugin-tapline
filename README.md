# Tapline for Dify

A Dify tool plugin for public web data from the [Tapline](https://tapline.sh) API. Every tool is read-only.

## Tools

| Tool | What it returns |
|---|---|
| **Web Search** | Up to 20 ranked Brave Search results: title, URL, description, date. |
| **YouTube Transcript** | The transcript of a video as plain text, its language, and whether YouTube generated it. |
| **Google Maps Search** | Places for a text query: name, address, phone, website, rating, review count, Maps URL. |
| **Tapline Request** | The JSON answer of any read-only Tapline endpoint for YouTube, TikTok, Instagram, X, LinkedIn, Facebook, Pinterest, Airbnb, Zillow, imovelweb, Indeed, Expedia, Google Maps, Brave Search, Bing or DuckDuckGo. |

Each tool gives a `json` output for workflows and a `text` output for the model.

### Web Search

| Parameter | Type | Required | Description |
|---|---|---|---|
| `query` | string | yes | The search query, at most 400 characters. `site:`, quotes and `-term` work. |
| `country` | string | no | Two-letter country code to search from. Default `us`. |
| `freshness` | select | no | `any` (default), `past_day`, `past_week`, `past_month` or `past_year`. |
| `safe_search` | select | no | `strict`, `moderate` (default) or `off`. |

`json`: `{"results": [{"title", "url", "description", "published_at", "age_label"}]}`

### YouTube Transcript

| Parameter | Type | Required | Description |
|---|---|---|---|
| `video` | string | yes | An eleven-character video ID, or a `watch?v=`, `youtu.be/`, `shorts/`, `embed/` or `live/` URL. |
| `language` | string | no | Preferred caption language, for example `en` or `pt-BR`. Without it, or when that language is missing, the video's spoken language is used. |

`json`: `{"video_id", "transcript", "language", "is_auto_generated"}`

### Google Maps Search

| Parameter | Type | Required | Description |
|---|---|---|---|
| `query` | string | yes | What to search for, as typed in the Maps search box, for example `coffee in Austin TX`. |
| `limit` | number | no | Places to return, 1 to 100. Default 20. |

`json`: `{"places": [{"name", "address", "phone", "website", "rating", "review_count", "url"}]}`

### Tapline Request

| Parameter | Type | Required | Description |
|---|---|---|---|
| `path` | string | yes | Endpoint path from <https://tapline.sh/docs>, for example `/v1/tiktok/profile`. It must start with `/v1/` and one of `youtube`, `tiktok`, `instagram`, `twitter`, `linkedin`, `facebook`, `pinterest`, `airbnb`, `zillow`, `indeed`, `expedia`, `google-maps`, `brave-search`, `bing`, `duckduckgo`, `imovelweb`. |
| `query_parameters` | string | no | A JSON object, for example `{"handle": "nasa"}`. |

The tool sends only `GET` requests to `api.tapline.sh`. It refuses any other path shape, a query string in the path, and `.` or `..` segments. `json` is the endpoint's answer; `text` is the same answer, cut at 20,000 characters.

## Setup

1. Install the plugin from the Dify Marketplace.
2. Get an API key at <https://tapline.sh>.
3. Open **Tools > Tapline > Authorize** and paste the key. Dify checks the key against Tapline's free account endpoint.
4. Add the tools to an Agent app or to Tool nodes in a Workflow.

## Credentials

A Tapline API key is required. The plugin sends it in the `X-API-Key` header. Each tool call uses Tapline credits; the key check does not.

## Connection requirements

The plugin makes outbound HTTPS requests to `api.tapline.sh` on port 443 only. Self-hosted Dify behind an egress firewall must allow this host. The plugin itself does not fetch user-supplied URLs. Some Tapline endpoints take a URL parameter (for example a LinkedIn profile URL, or `image_url` for Bing visual search); `tapline_request` passes it to Tapline, which fetches it on its servers.

## Privacy

See [PRIVACY.md](./PRIVACY.md).

## Source and support

- Source repository: <https://github.com/TaplineData/dify-plugin-tapline>
- Contact: hello@tapline.sh
