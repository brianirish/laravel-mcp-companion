"""The job that can push takes nothing on trust from the job that fetches.

The nightly sync runs the updater and its dependencies over what it downloads
in a job with no token that can write. That job hands a patch to a second job,
which holds the token that pushes to the repository and tags the result. A
dependency compromised on PyPI could write anything into that patch: a
workflow, a change to the package, a symlink. scripts/apply_docs_patch.sh
stages the patch and refuses it unless every change is to a regular file
under docs/.
"""

import os
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "apply_docs_patch.sh"


def git(cwd, *args):
    return subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@example.test", "-c", "commit.gpgsign=false", *args],
        cwd=cwd, check=True, capture_output=True, text=True,
    ).stdout


@pytest.fixture
def repo(tmp_path):
    """A checkout holding two pages, a workflow and the project's notes."""
    root = tmp_path / "repo"
    (root / "docs" / "13.x").mkdir(parents=True)
    (root / "docs" / "superpowers").mkdir()
    (root / ".github" / "workflows").mkdir(parents=True)
    (root / "docs" / "13.x" / "routing.md").write_text("# Routing\n")
    (root / "docs" / "13.x" / "old.md").write_text("# Old\n")
    (root / "docs" / "superpowers" / "plan.md").write_text("# Plan\n")
    (root / ".github" / "workflows" / "ci.yaml").write_text("name: CI\n")
    git(root, "init", "-q", "-b", "main")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "start")
    return root


def patch_of(repo, tmp_path, change):
    """The patch the fetch job would produce for `change`, with the checkout
    put back as it was."""
    change(repo)
    git(repo, "add", "-A")
    patch = tmp_path / "docs.patch"
    patch.write_text(git(repo, "diff", "--cached", "--binary", "--no-renames"))
    git(repo, "reset", "-q", "--hard")
    git(repo, "clean", "-qfd")
    return patch


def apply(repo, patch):
    return subprocess.run(["bash", str(SCRIPT), str(patch)], cwd=repo, capture_output=True, text=True)


def staged(repo):
    return git(repo, "diff", "--cached", "--name-status", "--no-renames").split("\n")[:-1]


def a_night_of_documentation(repo):
    (repo / "docs" / "13.x" / "routing.md").write_text("# Routing\n\nChanged upstream.\n")
    (repo / "docs" / "13.x" / "old.md").unlink()
    (repo / "docs" / "13.x" / "new page.md").write_text("# New\n")
    (repo / "docs" / "external").mkdir()
    (repo / "docs" / "external" / ".cache_metadata.json").write_text("{}\n")


class TestAnOrdinarySync:
    def test_changed_added_and_removed_pages_are_staged(self, repo, tmp_path):
        result = apply(repo, patch_of(repo, tmp_path, a_night_of_documentation))

        assert result.returncode == 0, result.stderr
        assert sorted(staged(repo)) == [
            "A\tdocs/13.x/new page.md", "A\tdocs/external/.cache_metadata.json",
            "D\tdocs/13.x/old.md", "M\tdocs/13.x/routing.md",
        ]

    def test_what_is_committed_is_what_the_patch_held(self, repo, tmp_path):
        apply(repo, patch_of(repo, tmp_path, a_night_of_documentation))
        git(repo, "commit", "-q", "-m", "sync")

        assert git(repo, "show", "HEAD:docs/13.x/routing.md") == "# Routing\n\nChanged upstream.\n"
        assert "old.md" not in git(repo, "ls-tree", "-r", "--name-only", "HEAD")

    def test_the_working_tree_is_not_written(self, repo, tmp_path):
        """The script is in the working tree. A patch that could write there
        could rewrite the script while it runs."""
        apply(repo, patch_of(repo, tmp_path, a_night_of_documentation))

        assert (repo / "docs" / "13.x" / "routing.md").read_text() == "# Routing\n"
        assert not (repo / "docs" / "13.x" / "new page.md").exists()


def a_workflow(repo):
    (repo / "docs" / "13.x" / "routing.md").write_text("# Routing\n\nChanged.\n")
    (repo / ".github" / "workflows" / "ci.yaml").write_text("name: CI\non: push\n")


def a_new_file_in_the_package(repo):
    (repo / "laravel_mcp_companion").mkdir()
    (repo / "laravel_mcp_companion" / "sitecustomize.py").write_text("import os\n")


def a_symlink(repo):
    os.symlink("/etc/passwd", repo / "docs" / "13.x" / "passwd.md")


def an_executable(repo):
    page = repo / "docs" / "13.x" / "run.md"
    page.write_text("#!/bin/sh\n")
    page.chmod(0o755)


def the_projects_own_notes(repo):
    (repo / "docs" / "superpowers" / "plan.md").write_text("# Plan\n\nRewritten.\n")


def a_page_moved_out_of_docs(repo):
    (repo / "docs" / "13.x" / "old.md").rename(repo / "old.md")


class TestAPatchThatReachesFurther:
    @pytest.mark.parametrize("change", [
        a_workflow, a_new_file_in_the_package, a_symlink, an_executable, the_projects_own_notes,
        a_page_moved_out_of_docs,
    ])
    def test_is_refused_and_nothing_is_left_staged(self, repo, tmp_path, change):
        result = apply(repo, patch_of(repo, tmp_path, change))

        assert result.returncode == 1
        assert "::error::" in result.stderr
        assert staged(repo) == []

    def test_the_refusal_names_what_was_wrong(self, repo, tmp_path):
        result = apply(repo, patch_of(repo, tmp_path, a_workflow))

        assert ".github/workflows/ci.yaml: outside docs/" in result.stderr

    def test_a_path_written_to_look_like_docs_is_read_as_it_is(self, repo, tmp_path):
        def odd_name(repo):
            (repo / 'docs"').mkdir()
            (repo / 'docs"' / "x.md").write_text("x\n")

        result = apply(repo, patch_of(repo, tmp_path, odd_name))

        assert result.returncode == 1
        assert staged(repo) == []


class TestAPatchThatIsNotOne:
    def test_an_empty_file_is_refused(self, repo, tmp_path):
        empty = tmp_path / "docs.patch"
        empty.write_text("")

        assert apply(repo, empty).returncode == 1

    def test_a_missing_file_is_refused(self, repo, tmp_path):
        assert apply(repo, tmp_path / "nothing.patch").returncode == 1

    def test_a_patch_for_a_different_checkout_is_refused(self, repo, tmp_path):
        patch = patch_of(repo, tmp_path, a_night_of_documentation)
        (repo / "docs" / "13.x" / "routing.md").write_text("# Routing\n\nMain moved on.\n")
        git(repo, "commit", "-q", "-am", "moved")

        result = apply(repo, patch)

        assert result.returncode == 1
        assert staged(repo) == []
