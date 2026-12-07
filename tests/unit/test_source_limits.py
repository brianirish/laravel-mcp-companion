"""What one documentation site can cost the updater is bounded.

The sites are trusted for content only. Each response was already limited to
20 MB, but a site that had been compromised could still do two things. It
could serve a page of a few hundred kilobytes that the HTML walks took a
minute to get through, which in the nightly job runs into the timeout and
fails every source's sync. And it could list thousands of pages, each at the
limit, and fill the disk.
"""

import time
from unittest.mock import patch

import pytest

from laravel_mcp_companion import docs_updater
from laravel_mcp_companion.docs_updater import (
    CommunityPackageFetcher,
    LearningResourceFetcher,
    ResponseTooLarge,
    SourceBudget,
    fetch_llms_index_docs,
    parse_html,
)

PROSE = "<p>" + "Words about the package. " * 20 + "</p>"


class TestAPageTooCostlyToWalkIsNotParsed:
    def test_an_ordinary_page_is_parsed(self):
        assert parse_html(f"<html><body><main>{PROSE}</main></body></html>").find("p") is not None

    def test_a_page_over_the_size_limit_is_refused(self):
        with pytest.raises(ResponseTooLarge):
            parse_html("<p>x</p>" * (docs_updater.MAX_HTML_BYTES // 8 + 1))

    def test_a_page_nested_too_deeply_is_refused(self):
        deep = "<div>" * (docs_updater.MAX_HTML_DEPTH + 50) + "x" + "</div>" * (docs_updater.MAX_HTML_DEPTH + 50)

        with pytest.raises(ResponseTooLarge):
            parse_html(deep)

    def test_the_depth_check_itself_is_quick_on_a_very_deep_page(self):
        deep = "<div>" * 16000 + "Repository" + "</div>" * 16000
        started = time.perf_counter()

        with pytest.raises(ResponseTooLarge):
            parse_html(deep)

        assert time.perf_counter() - started < 2.0


def serving(html: str):
    served = patch.object(docs_updater.urllib.request, "urlopen")
    mock = served.start()
    mock.return_value.__enter__.return_value.read.return_value = html.encode()
    return served


class TestTheHtmlWalksAreBounded:
    """Within the size and depth limits, the walks themselves must not be
    quadratic: these pages are a few hundred kilobytes and took most of a
    minute before the walks were bounded."""

    @pytest.fixture
    def fetcher(self, temp_dir):
        return CommunityPackageFetcher(temp_dir)

    def convert(self, fetcher, html):
        served = serving(html)
        try:
            started = time.perf_counter()
            result = fetcher._fetch_and_process_content("https://spatie.be/docs/x/v1/page", "spatie", "page")
            return result, time.perf_counter() - started
        finally:
            served.stop()

    def test_many_repository_labels_inside_nested_containers(self, fetcher):
        nest = "<div>" * 150
        unnest = "</div>" * 150
        page = f"<html><body><main>{PROSE}{nest}" + "<span>Repository</span>" * 1500 + f"{unnest}</main></body></html>"

        _, seconds = self.convert(fetcher, page)

        assert seconds < 5.0

    def test_a_large_number_on_its_own_is_removed_and_one_in_code_is_kept(self, fetcher):
        page = (
            f"<html><body><main><h1>Introduction</h1>{PROSE}<div><span>7654321</span></div>"
            "<pre><code>1234567</code></pre></main></body></html>"
        )

        result, _ = self.convert(fetcher, page)

        assert "7654321" not in result
        assert "1234567" in result

    def test_the_stats_block_of_a_real_spatie_page_is_still_removed(self, fetcher):
        page = (
            "<html><body><main><div><span>Repository</span><span>Open Issues</span><span>12,345,678</span></div>"
            f"<h1>Introduction</h1>{PROSE}</main></body></html>"
        )

        result, _ = self.convert(fetcher, page)

        assert "Words about the package." in result
        assert "Open Issues" not in result
        assert "12,345,678" not in result

    def test_a_page_too_deep_to_walk_is_a_failed_page_and_not_a_crash(self, fetcher):
        result, seconds = self.convert(fetcher, "<div>" * 16000 + "Repository" + "</div>" * 16000)

        assert result is None
        assert seconds < 2.0


class TestTheLaracastsFallback:
    def test_thousands_of_topic_links_under_one_parent(self, temp_dir):
        fetcher = LearningResourceFetcher(temp_dir)
        page = "<html><body><div>" + "".join(
            f'<a href="/topics/topic-{n}">Topic {n}</a>' for n in range(8000)
        ) + "</div></body></html>"
        started = time.perf_counter()

        topics = fetcher._extract_laracasts_topics(page)

        assert time.perf_counter() - started < 5.0
        assert 0 < len(topics) <= docs_updater.MAX_SOURCE_PAGES

    def test_a_topic_still_gets_the_description_beside_it(self, temp_dir):
        fetcher = LearningResourceFetcher(temp_dir)
        page = '<div><a href="/topics/eloquent">Eloquent</a><p>The ORM.</p></div>'

        assert fetcher._extract_laracasts_topics(page) == [
            {"url": "https://laracasts.com/topics/eloquent", "name": "Eloquent", "description": "The ORM."},
        ]


PREFIX = "https://docs.example.test/docs/"


def site(pages: int, page_bytes: int = 400):
    index = "\n".join(f"- [Page {n}]({PREFIX}page-{n}.md)" for n in range(pages))
    requested = []

    def fetch(url: str) -> bytes:
        requested.append(url)
        if url.endswith("llms.txt"):
            return index.encode()
        return (f"# {url}\n\n" + "x" * page_bytes).encode()

    return fetch, requested


class TestWhatOneSourceMayWrite:
    def test_an_index_listing_too_many_pages_is_a_failed_sync_that_fetches_none(self, temp_dir):
        fetch, requested = site(docs_updater.MAX_SOURCE_PAGES + 1)

        result = fetch_llms_index_docs("Example", f"{PREFIX}llms.txt", PREFIX, temp_dir, fetch)

        assert result is None
        assert requested == [f"{PREFIX}llms.txt"]
        assert list(temp_dir.glob("*.md")) == []

    def test_a_source_stops_writing_at_its_byte_limit(self, temp_dir, monkeypatch):
        monkeypatch.setattr(docs_updater, "MAX_SOURCE_BYTES", 5000)
        fetch, requested = site(40, page_bytes=1000)

        result = fetch_llms_index_docs("Example", f"{PREFIX}llms.txt", PREFIX, temp_dir, fetch)

        written = sum(path.stat().st_size for path in temp_dir.glob("*.md"))
        assert written <= 5000 + 200
        assert len(requested) < 10
        # Fewer saved than listed: a partial sync, which the report flags.
        assert len(result["sections"]) < result["total"] == 40

    def test_an_ordinary_source_is_written_whole(self, temp_dir):
        fetch, _ = site(12)

        result = fetch_llms_index_docs("Example", f"{PREFIX}llms.txt", PREFIX, temp_dir, fetch)

        assert len(result["sections"]) == result["total"] == 12

    def test_the_budget_counts_bytes_and_not_characters(self):
        budget = SourceBudget("Example", limit=10)

        assert budget.allows("é" * 5)
        assert not budget.allows("x")

    def test_a_navigation_listing_too_many_pages_is_not_used(self, temp_dir, monkeypatch):
        fetcher = CommunityPackageFetcher(temp_dir)
        links = "".join(f'<a href="/docs/v4/page-{n}">p</a>' for n in range(docs_updater.MAX_SOURCE_PAGES + 1))
        monkeypatch.setattr(fetcher, "_fetch_raw", lambda url: links.encode())

        assert fetcher._discover_pages("https://example.test/docs", r'href="/docs/(v\d+)/([a-z0-9-]+)"', "Example") is None

    def test_a_navigation_of_ordinary_size_is_read_in_order_without_repeats(self, temp_dir, monkeypatch):
        fetcher = CommunityPackageFetcher(temp_dir)
        links = "".join(f'<a href="/docs/v4/{page}">x</a>' for page in ["intro", "install", "intro", "usage", "install"])
        monkeypatch.setattr(fetcher, "_fetch_raw", lambda url: links.encode())

        assert fetcher._discover_pages("https://example.test/docs", r'href="/docs/(v\d+)/([a-z0-9-]+)"', "Example") \
            == ("v4", ["intro", "install", "usage"])
