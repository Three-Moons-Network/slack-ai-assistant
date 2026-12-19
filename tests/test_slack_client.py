"""Tests for the Slack client wrapper."""

from __future__ import annotations

import logging
from unittest.mock import patch

import pytest
from slack_sdk.errors import SlackApiError

from src.slack_client import SlackClient


class TestUploadFile:
    """Logging an upload must not break it (LogRecord reserves ``filename``)."""

    @patch("src.slack_client.WebClient")
    def test_upload_success_is_logged(self, mock_web_client, caplog):
        mock_web_client.return_value.files_upload_v2.return_value = {"ok": True}

        with caplog.at_level(logging.INFO, logger="src.slack_client"):
            result = SlackClient("token").upload_file(["C1"], b"data", "report.pdf")

        assert result == {"ok": True}
        assert caplog.records[0].file_name == "report.pdf"

    @patch("src.slack_client.WebClient")
    def test_upload_failure_raises_slack_error(self, mock_web_client, caplog):
        mock_web_client.return_value.files_upload_v2.side_effect = SlackApiError(
            "upload failed", {"error": "not_in_channel"}
        )

        with pytest.raises(SlackApiError):
            SlackClient("token").upload_file(["C1"], b"data", "report.pdf")

        assert caplog.records[0].file_name == "report.pdf"
