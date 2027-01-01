"""Score the search ranking against a set of questions with known answers.

`cases.json` holds each question and the page, or pages, that answer it. A
case is scored by where the first of those pages comes in the results: first,
in the top three, in the top ten, or not at all.

An expected page is named as search names it, without the Laravel version:
`queues.md` for the framework, `forge/servers/load-balancing.md` for a
service, `spatie/laravel-permission/introduction.md` for a package. A `*`
stands for any run of characters, so `herd/*/debugging/xdebug.md` is that
page on either platform.

The answers were written from knowing where Laravel's documentation keeps
each subject, before the ranking was run against them. Do not change an
expected page to whatever search returns today: the set is only worth
something while it says what the right answer is.

Print the table:

    uv run python -m tests.eval.ranking
"""

import fnmatch
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

from laravel_mcp_companion.mcp_tools import SUPPORTED_VERSIONS
from laravel_mcp_companion.tools.search import search

REPO_DOCS = Path(__file__).resolve().parents[2] / "docs"
CASES_PATH = Path(__file__).with_name("cases.json")
VERSION = SUPPORTED_VERSIONS[-1]
# How far down the results an answer is looked for.
DEPTH = 10

_VERSION_PREFIX = re.compile(r"^\d+\.x/")


def load_cases() -> List[Dict[str, Any]]:
    cases: List[Dict[str, Any]] = json.loads(CASES_PATH.read_text(encoding="utf-8"))
    return cases


def page_name(result_file: str) -> str:
    """A result's file as the cases name it: `13.x/queues.md` is `queues.md`."""
    return _VERSION_PREFIX.sub("", result_file)


def held_pages(docs: Path = REPO_DOCS, version: str = VERSION) -> List[str]:
    """Every page search can return, named as the cases name them."""
    pages = [p.name for p in (docs / version).glob("*.md")]
    for corpus in ("external", "packages"):
        root = docs / corpus
        pages += [p.relative_to(root).as_posix() for p in root.rglob("*.md")]
    return pages


def rank_of(case: Dict[str, Any], docs: Path = REPO_DOCS, version: str = VERSION) -> Optional[int]:
    """Where the first expected page comes in the results, from 1. None if
    it is not in the first DEPTH."""
    results = search(docs, docs / "external", case["query"], version=version, limit=DEPTH)["results"]
    for position, result in enumerate(results, start=1):
        name = page_name(result["file"])
        if any(fnmatch.fnmatchcase(name, pattern) for pattern in case["expect"]):
            return position
    return None


def evaluate(cases: Optional[List[Dict[str, Any]]] = None, docs: Path = REPO_DOCS) -> Dict[str, Any]:
    """Run every case. Returns the rank of each and the totals:

    `top1`, `top3`, `top10`: the share of cases answered at or above that rank.
    `mrr`: the mean of 1/rank, counting a miss as 0. It rewards an answer
    moving from third to first, which the three shares do not see.
    """
    cases = load_cases() if cases is None else cases
    ranks = [rank_of(case, docs) for case in cases]
    total = len(cases)

    def share(limit: int) -> float:
        return sum(1 for rank in ranks if rank is not None and rank <= limit) / total

    return {
        "cases": [{"query": case["query"], "rank": rank} for case, rank in zip(cases, ranks)],
        "total": total,
        "top1": share(1),
        "top3": share(3),
        "top10": share(DEPTH),
        "mrr": sum(1 / rank for rank in ranks if rank) / total,
    }


def report(scores: Dict[str, Any]) -> str:
    lines = [f"{'rank':>4}  question", f"{'----':>4}  --------"]
    for case in sorted(scores["cases"], key=lambda c: (c["rank"] is None, c["rank"] or 0)):
        lines.append(f"{case['rank'] if case['rank'] else 'miss':>4}  {case['query']}")
    lines.append("")
    lines.append(
        f"{scores['total']} questions: first {scores['top1']:.0%}, top three {scores['top3']:.0%}, "
        f"top ten {scores['top10']:.0%}, MRR {scores['mrr']:.3f}"
    )
    return "\n".join(lines)


if __name__ == "__main__":
    print(report(evaluate()))
