"""An index is built once, however many searches ask for it while it builds.

Each caller of get_index used to build its own copy of a cold index. A combined
index is about 58 MB, so forty concurrent searches from one client, with no
token needed over HTTP, held about 2 GB.
"""

import threading
import time

import pytest

from laravel_mcp_companion import doc_search
from laravel_mcp_companion.doc_search import Section, get_index


@pytest.fixture(autouse=True)
def empty_registry():
    doc_search.clear_indexes()
    yield
    doc_search.clear_indexes()


def sections():
    return [Section(version="12.x", filename="routing.md", heading="Routing", anchor="routing", text="routes and routing")]


def test_concurrent_requests_for_a_cold_index_build_it_once(temp_dir):
    builds = []
    release = threading.Event()

    def slow_loader():
        builds.append(1)
        release.wait(5)
        return sections()

    results = []
    threads = [threading.Thread(target=lambda: results.append(get_index(temp_dir, "k", slow_loader))) for _ in range(20)]
    for thread in threads:
        thread.start()
    time.sleep(0.2)
    release.set()
    for thread in threads:
        thread.join(5)

    assert len(builds) == 1
    assert len(results) == 20
    assert len({id(index) for index in results}) == 1


def test_a_failed_build_does_not_stop_the_next_one(temp_dir):
    def broken():
        raise OSError("disk went away")

    with pytest.raises(OSError):
        get_index(temp_dir, "k", broken)

    assert get_index(temp_dir, "k", sections).search("routing", 1)
    assert doc_search._building == {}
