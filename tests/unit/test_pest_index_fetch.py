"""Pest's documentation is read from the index its site publishes.

The index at pestphp.com/llms.txt lists every page, but not as a `.md`
address the way Filament's and Inertia's do. Each page is served as markdown
at `/docs/<page>/llms.txt`, so the last part of every address is the same and
the page's name is the part before it.
"""

import json

import pytest

from laravel_mcp_companion.docs_updater import (
    ALLOWED_FETCH_HOSTS,
    CommunityPackageFetcher,
    absolute_links,
    promote_headings,
    terminal_blocks_to_text,
)
from tests.conftest import load_fixture, urlopen_returning

INDEX = """# Pest

> Pest is an elegant PHP testing framework with a focus on simplicity.

- [Full Documentation](https://pestphp.com/llms-full.txt): Complete Pest documentation in a single file

## Getting Started

- [Installation](https://pestphp.com/docs/installation/llms.txt): Installing Pest.
- [Expectations](https://pestphp.com/docs/expectations/llms.txt): Set expectations.
- [Architecture Testing](/docs/arch-testing/llms.txt): Architecture testing.
- [Elsewhere](https://example.com/docs/not-pest/llms.txt): Another site.
- [Above the docs](https://pestphp.com/docs/../account/llms.txt): Not a documentation page.
"""


def _page(title):
    return (f"# {title}\n\n> **Note:** Pest requires PHP 8.4+ to run.\n\n"
            f"This page explains {title}. " + "More detail follows. " * 10).encode()


@pytest.fixture
def fetcher(temp_dir):
    return CommunityPackageFetcher(temp_dir)


def _fetch(fetcher, monkeypatch, index=INDEX, pages=None):
    url_map = {"pestphp.com/llms.txt": index.encode()}
    url_map.update(pages if pages is not None else {
        "docs/installation/llms.txt": _page("Installation"),
        "docs/expectations/llms.txt": _page("Expectations"),
        "docs/arch-testing/llms.txt": _page("Architecture Testing"),
    })
    monkeypatch.setattr("laravel_mcp_companion.docs_updater.urllib.request.urlopen", urlopen_returning(b"", url_map=url_map))
    return fetcher.fetch_package_docs("pest", force=True)


class TestPestFromItsIndex:
    def test_each_page_is_saved_under_the_name_before_llms_txt(self, fetcher, monkeypatch):
        assert _fetch(fetcher, monkeypatch) is True

        package_dir = fetcher.get_package_cache_path("pest")
        assert sorted(p.name for p in package_dir.glob("*.md")) == [
            "arch-testing.md", "expectations.md", "installation.md",
        ]

    def test_a_saved_page_names_where_it_came_from_and_keeps_its_text(self, fetcher, monkeypatch):
        _fetch(fetcher, monkeypatch)

        saved = (fetcher.get_package_cache_path("pest") / "installation.md").read_text()
        assert saved.startswith("Source: https://pestphp.com/docs/installation/llms.txt\n\n# Installation")
        assert "This page explains Installation." in saved

    def test_only_pages_under_the_docs_path_are_fetched(self, fetcher, monkeypatch):
        """The single-file export, another site and a path that climbs out of
        /docs/ are all in the index. None has a response mapped, so fetching
        any of them would fail the sync."""
        _fetch(fetcher, monkeypatch)

        metadata = json.loads(fetcher.get_cache_metadata_path("pest").read_text())
        assert metadata["sections_count"] == metadata["total_sections"] == 3
        assert metadata["source_type"] == "llms_index"
        assert "version" not in metadata

    def test_a_page_the_index_drops_is_removed(self, fetcher, monkeypatch):
        stale = fetcher.get_package_cache_path("pest") / "higher-order-testing.md"
        stale.write_text("A page Pest no longer publishes")

        _fetch(fetcher, monkeypatch)

        assert not stale.exists()

    def test_an_index_with_no_pest_pages_is_a_failed_sync(self, fetcher, monkeypatch):
        assert _fetch(fetcher, monkeypatch, index="# Pest\n\nNothing here yet.\n", pages={}) is False

    def test_the_recorded_index_yields_its_pages(self, fetcher, monkeypatch):
        """tests/fixtures/pest_llms.txt is the index as the site served it on
        2026-12-31."""
        assert _fetch(fetcher, monkeypatch, index=load_fixture("pest_llms.txt"),
                      pages={"pestphp.com/docs/": _page("a Pest page")}) is True

        saved = {p.stem for p in fetcher.get_package_cache_path("pest").glob("*.md")}
        assert {"installation", "writing-tests", "expectations", "datasets", "arch-testing", "mocking"} <= saved
        assert len(saved) >= 40
        assert "llms" not in saved and "llms-full" not in saved

    def test_a_redirect_to_the_site_is_allowed(self):
        assert {"pestphp.com"} <= ALLOWED_FETCH_HOSTS


TERMINAL = ('<div class="terminal not-prose"><div class="l">&nbsp;&nbsp;<span class="chip warn">WARN</span>'
            '&nbsp;&nbsp;<span class="white">Tests\\Feature\\HomepageTest</span></div>'
            '<div class="l">&nbsp;</div>'
            '<div class="l row"><span>&nbsp;&nbsp;<span class="amber">-</span> it has home</span>'
            '<span class="gray">0.01s</span></div></div>')


class TestTerminalOutput:
    """Pest shows what a command prints as nested <div> and <span>."""

    def test_a_block_becomes_fenced_text_one_line_for_each_row(self):
        page = f"Run it:\n\n{TERMINAL}\n\nThen read on."

        assert terminal_blocks_to_text(page) == (
            "Run it:\n\n```text\n  WARN  Tests\\Feature\\HomepageTest\n\n  - it has home 0.01s\n```\n\nThen read on."
        )

    def test_every_block_on_a_page_is_converted(self):
        converted = terminal_blocks_to_text(f"{TERMINAL}\n\nBetween.\n\n{TERMINAL}")

        assert converted.count("```text") == 2
        assert "<div" not in converted and "<span" not in converted
        assert "Between." in converted

    def test_a_block_that_is_never_closed_is_left_alone(self):
        page = 'Before.\n\n<div class="terminal not-prose"><div class="l">half a block'

        assert terminal_blocks_to_text(page) == page

    def test_a_page_without_one_is_unchanged(self):
        page = "# Datasets\n\n<div class=\"collection-method-list\">kept</div>\n"

        assert terminal_blocks_to_text(page) == page

    def test_a_long_run_of_unclosed_blocks_is_quick(self):
        import time

        page = '<div class="terminal">' * 20_000
        started = time.monotonic()
        terminal_blocks_to_text(page)

        assert time.monotonic() - started < 2

    def test_a_block_of_nothing_but_spacer_rows_is_quick(self):
        """Blank rows were popped off the front of a list one at a time."""
        import time

        page = '<div class="terminal">' + '<div class="l">&nbsp;</div>' * 300_000 + "</div>"
        started = time.monotonic()
        converted = terminal_blocks_to_text(page)

        assert time.monotonic() - started < 3
        assert converted == "```text\n\n```"

    def test_a_page_that_opens_with_many_quoted_lines_is_quick(self, fetcher, monkeypatch):
        """The banner a page opens with was dropped the same way."""
        import time

        body = b">\n" * 400_000 + _page("Installation")
        started = time.monotonic()
        _fetch(fetcher, monkeypatch, pages={
            "docs/installation/llms.txt": body,
            "docs/expectations/llms.txt": _page("Expectations"),
            "docs/arch-testing/llms.txt": _page("Architecture Testing"),
        })

        assert time.monotonic() - started < 5
        saved = (fetcher.get_package_cache_path("pest") / "installation.md").read_text()
        assert saved.startswith("Source: https://pestphp.com/docs/installation/llms.txt\n\n# Installation")

    def test_a_fetched_page_is_saved_without_the_markup(self, fetcher, monkeypatch):
        body = _page("Skipping Tests") + f"\n\n{TERMINAL}\n".encode()
        _fetch(fetcher, monkeypatch, pages={
            "docs/installation/llms.txt": body,
            "docs/expectations/llms.txt": _page("Expectations"),
            "docs/arch-testing/llms.txt": _page("Architecture Testing"),
        })

        saved = (fetcher.get_package_cache_path("pest") / "installation.md").read_text()
        assert "```text\n  WARN  Tests\\Feature\\HomepageTest" in saved
        assert "<div" not in saved

    def test_fields_side_by_side_in_a_row_are_kept_apart(self):
        """The site spaces them with CSS, so the markup has nothing between."""
        row = ('<div class="terminal not-prose"><div class="l row"><span class="white">app/Actions/DeleteUser.php</span>'
               '<span class="lead"></span><span class="yellow">pr18 67%</span></div></div>')

        assert terminal_blocks_to_text(row) == "```text\napp/Actions/DeleteUser.php  pr18 67%\n```"


class TestLinksToTheSite:
    def test_a_link_by_path_is_pointed_at_the_site(self):
        page = "See [Hooks](/docs/hooks) and [Datasets](/docs/datasets#bound)."

        assert absolute_links(page, "https://pestphp.com") == (
            "See [Hooks](https://pestphp.com/docs/hooks) and [Datasets](https://pestphp.com/docs/datasets#bound)."
        )

    def test_a_link_that_names_a_host_is_left_alone(self):
        page = "[PHP](https://php.net/releases/), [CDN](//cdn.example.com/x), [top](#installation), [here](hooks)"

        assert absolute_links(page, "https://pestphp.com") == page

    def test_a_fetched_page_is_saved_with_its_links_pointed_at_the_site(self, fetcher, monkeypatch):
        body = _page("Installation") + b"\n\nNext, read about [Writing Tests](/docs/writing-tests).\n"
        _fetch(fetcher, monkeypatch, pages={
            "docs/installation/llms.txt": body,
            "docs/expectations/llms.txt": _page("Expectations"),
            "docs/arch-testing/llms.txt": _page("Architecture Testing"),
        })

        saved = (fetcher.get_package_cache_path("pest") / "installation.md").read_text()
        assert "[Writing Tests](https://pestphp.com/docs/writing-tests)" in saved


class TestHeadingLevels:
    """Search splits a page into sections at its ## headings."""

    def test_a_page_with_only_third_level_headings_has_them_raised(self):
        page = "# Expectations\n\nIntro.\n\n### `toBe()`\n\nText.\n\n#### Note\n\nMore.\n\n### `toBeArray()`\n\nText.\n"

        assert promote_headings(page) == (
            "# Expectations\n\nIntro.\n\n## `toBe()`\n\nText.\n\n### Note\n\nMore.\n\n## `toBeArray()`\n\nText.\n"
        )

    def test_a_page_that_has_a_second_level_heading_is_left_alone(self):
        page = "# Datasets\n\n## Bound Datasets\n\n### An Aside\n\nText.\n"

        assert promote_headings(page) == page

    def test_a_page_with_no_third_level_heading_is_left_alone(self):
        page = "# Why Pest\n\nOne long page.\n\n#### A Small Note\n"

        assert promote_headings(page) == page

    def test_a_line_in_a_code_block_is_not_a_heading(self):
        page = "# Setup\n\n```bash\n## not a heading\n### nor this\n```\n\n### Real\n\nText.\n"

        assert promote_headings(page) == "# Setup\n\n```bash\n## not a heading\n### nor this\n```\n\n## Real\n\nText.\n"

    def test_a_fetched_page_is_split_where_its_entries_are(self, fetcher, monkeypatch):
        body = b"# Expectations\n\n" + b"".join(
            f"### `{name}()`\n\nThis expectation checks the value. More detail follows here.\n\n".encode()
            for name in ("toBe", "toBeArray", "toBeEmpty")
        )
        _fetch(fetcher, monkeypatch, pages={
            "docs/installation/llms.txt": _page("Installation"),
            "docs/expectations/llms.txt": body,
            "docs/arch-testing/llms.txt": _page("Architecture Testing"),
        })

        saved = (fetcher.get_package_cache_path("pest") / "expectations.md").read_text()
        assert saved.count("\n## `") == 3 and "\n### `" not in saved
