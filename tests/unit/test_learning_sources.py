"""The learning source whose upstream moved.

Laracasts: laracasts.com/topics became a 404, so the topic index was never
saved. The topic list lives on laracasts.com/series.

Laravel Learn (formerly Laravel Bootcamp) was dropped as a source in December
2026, when laravel.com/learn began redirecting to Laravel's YouTube channel.
"""

import urllib.error
from unittest.mock import patch

import pytest

from laravel_mcp_companion.docs_updater import LearningResourceFetcher
from tests.conftest import load_fixture


@pytest.fixture
def fetcher(temp_dir):
    return LearningResourceFetcher(temp_dir)


class TestLaracastsTopicIndex:
    def test_the_topic_index_is_saved_from_where_laracasts_lists_topics_now(self, fetcher):
        def respond(url, *args, **kwargs):
            if url.rstrip("/").endswith("/topics"):
                raise urllib.error.HTTPError(url, 404, "Not Found", None, None)
            return load_fixture("laracasts_index.html").encode()

        with patch.object(fetcher, "_retry_request", side_effect=respond):
            assert fetcher.fetch_learning_source("laracasts-index", force=True) is True

        assert (fetcher.get_source_cache_path("laracasts-index") / "topics.md").exists()


class TestLaravelLearnIsNoLongerASource:
    def test_laravel_learn_is_not_configured(self, fetcher):
        assert "laravel-bootcamp" not in fetcher.learning_sources

    def test_asking_for_it_fails_without_a_request(self, fetcher):
        with patch.object(fetcher, "_retry_request") as request:
            assert fetcher.fetch_learning_source("laravel-bootcamp", force=True) is False

        request.assert_not_called()
