"""The updater can identify itself to GitHub's API, and only to GitHub's API.

Without a token GitHub allows 60 API requests an hour from one address. A
runner shares its address with other people's jobs, and on 30 November 2026
the nightly sync started on one that had none left: five Laravel versions
went unchecked and the run failed. With a token the allowance belongs to the
token. The token is taken from a variable of the updater's own, so that one
left in the environment for another tool is never sent.
"""

import io
import json
import urllib.request
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from laravel_mcp_companion import docs_updater
from laravel_mcp_companion.docs_updater import DocsUpdater

TOKEN = "test-token-not-a-real-one"

BRANCH = {
    "commit": {
        "sha": "abc1234def",
        "html_url": "https://github.com/laravel/docs/commit/abc1234def",
        "commit": {"committer": {"date": "2026-01-01T00:00:00Z"}, "message": "Update"},
    },
}


def response(body: bytes) -> MagicMock:
    served = MagicMock()
    served.__enter__.return_value = io.BytesIO(body)
    return served


def sent(mock_urlopen) -> urllib.request.Request:
    return mock_urlopen.call_args.args[0]


@pytest.fixture
def with_token(monkeypatch):
    monkeypatch.setenv("DOCS_GITHUB_TOKEN", TOKEN)


@pytest.fixture
def without_token(monkeypatch):
    monkeypatch.delenv("DOCS_GITHUB_TOKEN", raising=False)


@pytest.fixture
def updater(tmp_path):
    return DocsUpdater(tmp_path, "12.x")


class TestTheApiIsAskedWithTheToken:
    @patch("laravel_mcp_companion.docs_updater.urllib.request.urlopen")
    def test_the_latest_commit(self, mock_urlopen, updater, with_token):
        mock_urlopen.return_value = response(json.dumps(BRANCH).encode())

        updater.get_latest_commit()

        assert sent(mock_urlopen).get_header("Authorization") == f"Bearer {TOKEN}"

    @patch("laravel_mcp_companion.docs_updater.urllib.request.urlopen")
    def test_the_list_of_versions(self, mock_urlopen, tmp_path, with_token):
        mock_urlopen.return_value = response(json.dumps([{"name": "12.x"}, {"name": "13.x"}]).encode())

        docs_updater.get_supported_versions(cache_file=tmp_path / ".versions_cache.json")

        assert sent(mock_urlopen).get_header("Authorization") == f"Bearer {TOKEN}"


class TestNoTokenIsSent:
    @patch("laravel_mcp_companion.docs_updater.urllib.request.urlopen")
    def test_when_none_is_set(self, mock_urlopen, updater, without_token):
        mock_urlopen.return_value = response(json.dumps(BRANCH).encode())

        updater.get_latest_commit()

        assert sent(mock_urlopen).get_header("Authorization") is None

    @patch("laravel_mcp_companion.docs_updater.urllib.request.urlopen")
    def test_when_it_is_blank(self, mock_urlopen, updater, monkeypatch):
        monkeypatch.setenv("DOCS_GITHUB_TOKEN", "  ")
        mock_urlopen.return_value = response(json.dumps(BRANCH).encode())

        updater.get_latest_commit()

        assert sent(mock_urlopen).get_header("Authorization") is None

    @pytest.mark.parametrize("malformed", [f"{TOKEN}\nsecond-line", f"{TOKEN}\rx", f"{TOKEN} {TOKEN}"])
    @patch("laravel_mcp_companion.docs_updater.urllib.request.urlopen")
    def test_when_it_holds_a_character_no_token_has(self, mock_urlopen, updater, monkeypatch, caplog, malformed):
        """Read from a file with two lines, the token held a line break.
        http.client refused the header with an error quoting the whole token,
        and that error reached the log and update_laravel_docs's result."""
        monkeypatch.setenv("DOCS_GITHUB_TOKEN", malformed)
        monkeypatch.setattr(docs_updater, "_warned_about_malformed_token", False)
        mock_urlopen.return_value = response(json.dumps(BRANCH).encode())

        with caplog.at_level("WARNING", logger="laravel-docs-updater"):
            updater.get_latest_commit()

        assert sent(mock_urlopen).get_header("Authorization") is None
        assert "DOCS_GITHUB_TOKEN" in caplog.text
        assert TOKEN not in caplog.text

    @patch("laravel_mcp_companion.docs_updater.urllib.request.urlopen")
    def test_from_a_token_meant_for_another_tool(self, mock_urlopen, updater, without_token, monkeypatch):
        monkeypatch.setenv("GITHUB_TOKEN", "someone-elses")
        monkeypatch.setenv("GH_TOKEN", "someone-elses")
        mock_urlopen.return_value = response(json.dumps(BRANCH).encode())

        updater.get_latest_commit()

        assert sent(mock_urlopen).get_header("Authorization") is None

    @patch("laravel_mcp_companion.docs_updater.urllib.request.urlopen")
    def test_with_the_archive_download(self, mock_urlopen, updater, with_token):
        """The archive comes from github.com, not from the API, and needs no token."""
        mock_urlopen.return_value = response(b"not a zip")

        with patch("laravel_mcp_companion.docs_updater.time.sleep"), pytest.raises(Exception):
            updater.download_documentation()

        for call in mock_urlopen.call_args_list:
            assert call.args[0].get_header("Authorization") is None

    @patch("laravel_mcp_companion.docs_updater.urllib.request.urlopen")
    def test_to_a_documentation_site(self, mock_urlopen, tmp_path, with_token):
        mock_urlopen.return_value = response(b"# Page\n")
        fetcher = docs_updater.ExternalDocsFetcher(tmp_path)

        fetcher._retry_request("https://docs.vapor.build/introduction.md")

        assert sent(mock_urlopen).get_header("Authorization") is None


class TestARedirect:
    def follow(self, origin: str, target: str) -> urllib.request.Request:
        guard = docs_updater.RedirectGuard()
        request = urllib.request.Request(origin, headers={"Authorization": f"Bearer {TOKEN}", "User-Agent": "test"})
        return guard.redirect_request(request, io.BytesIO(b""), 301, "Moved", {}, target)

    def test_within_the_api_keeps_the_token(self):
        """GitHub answers a renamed repository with a redirect to its numeric address."""
        followed = self.follow(
            "https://api.github.com/repos/laravel/docs/branches/13.x",
            "https://api.github.com/repositories/1234/branches/13.x",
        )

        assert followed.get_header("Authorization") == f"Bearer {TOKEN}"

    @pytest.mark.parametrize("target", [
        "https://github.com/laravel/docs",
        "https://codeload.github.com/laravel/docs/zip/refs/heads/13.x",
        "https://raw.githubusercontent.com/laravel/docs/13.x/readme.md",
        "https://laravel.com/docs",
    ])
    def test_to_any_other_host_drops_it(self, target):
        followed = self.follow("https://api.github.com/repos/laravel/docs/branches/13.x", target)

        assert followed.get_header("Authorization") is None
        assert followed.get_header("User-agent") == "test"


def test_the_operations_guide_names_the_variable():
    operations = (Path(__file__).resolve().parents[2] / "OPERATIONS.md").read_text(encoding="utf-8")

    assert f"`{docs_updater.GITHUB_TOKEN_VARIABLE}`" in operations
