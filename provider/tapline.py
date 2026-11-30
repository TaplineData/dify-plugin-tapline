from typing import Any

from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

from tapline_api import TaplineApiError, fetch_tapline_json


class TaplineProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        """Check the API key against the free account endpoint, which spends no credits."""
        try:
            fetch_tapline_json("/v1/account/credits", {}, credentials["tapline_api_key"], timeout=15)
        except TaplineApiError as e:
            raise ToolProviderCredentialValidationError(str(e)) from e
