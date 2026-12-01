# Privacy Policy: Tapline plugin for Dify

This plugin connects Dify to the Tapline API (`https://api.tapline.sh`).

## Data sent

Each tool sends its inputs to the Tapline API, and nothing else:

- **Web Search**: the search query and the country, freshness and safe-search settings.
- **YouTube Transcript**: the video ID and the preferred language.
- **Google Maps Search**: the search query and the result limit.
- **Tapline Request**: the endpoint path and the query parameters. Some endpoints take a URL parameter (for example a LinkedIn profile URL); Tapline fetches that URL on its servers.

Every request carries the Tapline API key from the plugin credentials in the `X-API-Key` header. It also carries a `User-Agent: tapline-dify-plugin/<version>` header that names this plugin; it holds no personal data. When you save the credentials, the plugin sends the key to Tapline's account endpoint to check it.

## Data received

The tools return public data: search results, video transcripts, place listings and public profiles, posts, listings or job ads. Some of it can name people or businesses, as the public source shows it.

## Data stored

The plugin stores no inputs, results or credentials and keeps no logs of its own. Dify stores the API key in its credential store.

## Third parties

Tapline processes each request and gets the data from the public source it names (for example Brave Search, YouTube or Google Maps). Tapline's handling and retention of requests are described in its privacy policy at <https://tapline.sh>.

## Contact

hello@tapline.sh
