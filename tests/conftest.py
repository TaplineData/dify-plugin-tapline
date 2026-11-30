from unittest.mock import MagicMock

import pytest


@pytest.fixture
def build_tool():
    def build(tool_class):
        tool = tool_class.__new__(tool_class)
        tool.runtime = MagicMock(credentials={"tapline_api_key": "test-key"})
        tool.create_text_message = lambda text: ("text", text)
        tool.create_json_message = lambda body: ("json", body)
        return tool

    return build
