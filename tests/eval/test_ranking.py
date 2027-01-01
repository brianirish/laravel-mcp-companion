"""The search ranking, scored against questions with known answers.

The scores are a floor, like the coverage figure in pytest.ini: each sits a
few points under what the ranking scored when it was last measured, so a
change that makes search worse fails here, and one that makes it better is a
reason to raise the floor. See ranking.py for how a case is scored.

The tests that read docs/ are marked `corpus`: the documentation changes
every night, and the nightly pull request is not held back by them.
"""

import fnmatch

import pytest

from tests.eval import ranking

# Measured on 2026-12-31 over 69 questions: first 67%, top three 83%, top ten
# 96%, MRR 0.764.
FLOOR_TOP3 = 0.78
FLOOR_TOP10 = 0.91
FLOOR_MRR = 0.72


class TestTheCases:
    def test_each_has_a_question_and_at_least_one_answer(self):
        for case in ranking.load_cases():
            assert case["query"].strip(), case
            assert case["expect"], f"{case['query']!r} names no answer"

    def test_no_question_is_asked_twice(self):
        queries = [case["query"] for case in ranking.load_cases()]

        assert len(queries) == len(set(queries))

    @pytest.mark.corpus
    def test_every_answer_is_a_page_that_is_held(self):
        """A page that was renamed or removed upstream shows up here, as a
        case to correct, and not below as a ranking that got worse."""
        held = ranking.held_pages()
        missing = [
            (case["query"], pattern)
            for case in ranking.load_cases()
            for pattern in case["expect"]
            if not fnmatch.filter(held, pattern)
        ]

        assert not missing, f"answers that are not held: {missing}"


@pytest.mark.corpus
class TestTheRanking:
    @pytest.fixture(scope="class")
    def scores(self):
        scores = ranking.evaluate()
        print("\n" + ranking.report(scores))
        return scores

    def test_the_answer_is_in_the_top_three_as_often_as_before(self, scores):
        assert scores["top3"] >= FLOOR_TOP3, ranking.report(scores)

    def test_the_answer_is_in_the_top_ten_as_often_as_before(self, scores):
        assert scores["top10"] >= FLOOR_TOP10, ranking.report(scores)

    def test_answers_sit_as_high_as_before(self, scores):
        assert scores["mrr"] >= FLOOR_MRR, ranking.report(scores)


class TestTheScorer:
    """On a corpus of three small pages, so the arithmetic can be checked by hand."""

    @pytest.fixture
    def docs(self, tmp_path):
        version = tmp_path / ranking.VERSION
        version.mkdir()
        (version / "queues.md").write_text("# Queues\n\n## Failed Jobs\n\nRetry a failed job with the retry command.\n")
        (version / "mail.md").write_text("# Mail\n\n## Attachments\n\nAttach a file to an email message.\n")
        (version / "cache.md").write_text("# Cache\n\n## Storing Items\n\nStore an item in the cache for ten minutes.\n")
        return tmp_path

    def test_a_result_is_named_without_the_version(self):
        assert ranking.page_name("13.x/queues.md") == "queues.md"
        assert ranking.page_name("forge/servers/load-balancing.md") == "forge/servers/load-balancing.md"

    def test_the_rank_is_where_the_first_expected_page_comes(self, docs):
        assert ranking.rank_of({"query": "retry a failed job", "expect": ["queues.md"]}, docs) == 1

    def test_a_pattern_stands_for_any_page_it_matches(self, docs):
        assert ranking.rank_of({"query": "attach a file to an email", "expect": ["m*.md"]}, docs) == 1

    def test_a_page_that_is_not_returned_is_a_miss(self, docs):
        assert ranking.rank_of({"query": "retry a failed job", "expect": ["horizon.md"]}, docs) is None

    def test_the_totals_count_a_miss_as_nothing(self, docs):
        scores = ranking.evaluate([
            {"query": "retry a failed job", "expect": ["queues.md"]},
            {"query": "retry a failed job", "expect": ["horizon.md"]},
        ], docs)

        assert [case["rank"] for case in scores["cases"]] == [1, None]
        assert scores["top1"] == scores["top3"] == scores["top10"] == 0.5
        assert scores["mrr"] == 0.5

    def test_the_report_lists_misses_last_and_ends_with_the_totals(self, docs):
        text = ranking.report(ranking.evaluate([
            {"query": "no such subject anywhere", "expect": ["horizon.md"]},
            {"query": "retry a failed job", "expect": ["queues.md"]},
        ], docs))

        lines = text.splitlines()
        assert lines[2].split() == ["1", "retry", "a", "failed", "job"]
        assert lines[3].startswith("miss")
        assert lines[-1].startswith("2 questions: first 50%")
