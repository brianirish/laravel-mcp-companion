"""The GitHub Actions workflows that test, sync and publish the project.

Each test names a way these have broken before, or a promise another part of
the repository makes about them.
"""

import re
from pathlib import Path

import pytest
import yaml

WORKFLOWS = Path(__file__).resolve().parents[2] / ".github" / "workflows"


def load(name: str) -> dict:
    return yaml.safe_load((WORKFLOWS / name).read_text(encoding="utf-8"))


def text(name: str) -> str:
    return (WORKFLOWS / name).read_text(encoding="utf-8")


def triggers(workflow: dict) -> dict:
    # YAML 1.1 reads the bare key `on` as the boolean True.
    found = workflow.get("on", workflow.get(True))
    if isinstance(found, str):
        return {found: None}
    assert isinstance(found, dict), "workflow has no triggers"
    return found


def run_scripts(workflow: dict) -> str:
    return "\n".join(
        step.get("run", "")
        for job in workflow["jobs"].values()
        for step in job["steps"]
    )


@pytest.mark.parametrize("name", sorted(p.name for p in WORKFLOWS.glob("*.y*ml")))
def test_every_workflow_parses_and_has_a_job(name):
    workflow = load(name)
    assert workflow["jobs"]
    assert triggers(workflow)


class TestCI:
    def test_runs_on_pull_requests_and_on_main(self):
        on = triggers(load("ci.yaml"))
        assert "pull_request" in on
        assert on["push"]["branches"] == ["main"]

    def test_reports_the_check_the_ruleset_on_main_requires(self):
        """The ruleset requires a check named ci-test. A job under any other
        name leaves every pull request waiting on a check that never comes."""
        jobs = load("ci.yaml")["jobs"]
        assert "ci-test" in jobs
        assert jobs["ci-test"].get("name", "ci-test") == "ci-test"

    def test_runs_the_same_checks_a_contributor_is_asked_to_run(self):
        script = run_scripts(load("ci.yaml"))
        for command in ("ruff check", "mypy", "pytest", "-m e2e", "-m bench", "uv sync --frozen"):
            assert command in script, command

    def test_the_nightly_docs_branch_skips_only_the_corpus_tests(self):
        script = run_scripts(load("ci.yaml"))
        assert "update-laravel-docs" in script
        assert "not corpus" in script

    def test_can_only_read_the_repository(self):
        assert load("ci.yaml")["permissions"] == {"contents": "read"}

    def test_tests_the_oldest_and_the_newest_python_the_readme_names(self):
        """The README says Python 3.12 or newer. ci-test runs the oldest
        version pyproject.toml allows; a second job, which the ruleset does
        not require, runs the tests on the newest."""
        jobs = load("ci.yaml")["jobs"]
        pyproject = (Path(__file__).resolve().parents[2] / "pyproject.toml").read_text(encoding="utf-8")
        oldest = re.search(r'requires-python = ">=(3\.\d+)"', pyproject).group(1)

        def pythons(job: dict) -> list[str]:
            script = "\n".join(step.get("run", "") for step in job["steps"])
            return re.findall(r"--python (3\.\d+)", script)

        assert pythons(jobs["ci-test"]) == [oldest]
        newest = pythons(jobs["newest-python"])
        assert newest and all(tuple(map(int, v.split("."))) > tuple(map(int, oldest.split("."))) for v in newest)
        assert "pytest" in "\n".join(step.get("run", "") for step in jobs["newest-python"]["steps"])


class TestReleaseImage:
    def test_builds_on_version_tags_and_docs_tags(self):
        on = triggers(load("release.yaml"))
        assert on["push"]["tags"] == ["v*", "docs-*"]
        assert "workflow_dispatch" in on

    def test_publishes_both_platforms(self):
        """From January to November 2026 the image was amd64 only: the build
        step named two platforms and built one, and nothing looked."""
        workflow = load("release.yaml")
        build = next(
            step for job in workflow["jobs"].values() for step in job["steps"]
            if "build-push-action" in step.get("uses", "")
        )
        assert build["with"]["platforms"] == "linux/amd64,linux/arm64"
        assert "imagetools inspect" in run_scripts(workflow), (
            "the workflow should check the published manifest lists both platforms"
        )

    def test_a_docs_tag_is_built_from_released_code(self):
        script = run_scripts(load("release.yaml"))
        assert "scripts/release_tree.sh" in script
        assert "--moving-tag" in script

    def test_a_build_is_never_cancelled_by_another_tag(self):
        """A shared queue keeps one waiting run and cancels the rest, which
        could drop a release build behind a nightly one."""
        concurrency = load("release.yaml")["concurrency"]
        assert concurrency["cancel-in-progress"] is False
        assert "inputs.tag" in concurrency["group"]
        assert "github.ref_name" in concurrency["group"]

    def test_only_the_image_job_can_write_packages(self):
        workflow = load("release.yaml")
        assert workflow["permissions"] == {"contents": "read"}
        writers = [name for name, job in workflow["jobs"].items()
                   if job.get("permissions", {}).get("packages") == "write"]
        assert len(writers) == 1


class TestDocsUpdate:
    def test_runs_nightly_and_can_be_run_by_hand(self):
        on = triggers(load("docs-update.yaml"))
        assert on["schedule"]
        assert "dry_run" in on["workflow_dispatch"]["inputs"]

    def test_never_waits_on_every_check(self):
        """`gh pr checks --watch` returns when every check has finished,
        required or not. One that never finished held the sync for six weeks."""
        assert not re.search(r"gh pr checks[^\n]*--watch", run_scripts(load("docs-update.yaml")))

    def test_pushes_as_an_app_so_that_other_workflows_run(self):
        """A push or pull request made with the workflow's own token starts no
        other workflow: no CI on the pull request, no image for the tag. So
        every step that pushes, opens or tags uses the token of a GitHub App."""
        publish = load("docs-update.yaml")["jobs"]["publish"]
        writes = [
            step for step in publish["steps"]
            if re.search(r"git push|gh pr (create|merge|close)", step.get("run", ""))
        ]
        assert len(writes) >= 4
        for step in writes:
            assert step["env"]["GH_TOKEN"] == "${{ steps.app.outputs.token }}", step["name"]
        assert "persist-credentials: false" in text("docs-update.yaml")

    def test_the_app_token_can_write_contents_and_pull_requests_and_nothing_else(self):
        """It replaced a personal access token with every scope its owner had,
        which as an administrator could push to main past the rulesets."""
        workflow = load("docs-update.yaml")
        mints = [
            step for job in workflow["jobs"].values() for step in job["steps"]
            if "actions/create-github-app-token@" in step.get("uses", "")
        ]
        assert len(mints) == 2
        for step in mints:
            asked = {key: value for key, value in step["with"].items() if key.startswith("permission-")}
            assert asked == {"permission-contents": "write", "permission-pull-requests": "write"}
            assert "repositories" not in step["with"] and "owner" not in step["with"]
        assert "PAT_FOR_WORKFLOWS" not in text("docs-update.yaml")

    def test_asks_github_with_the_token_that_can_only_read(self):
        """Without a token the API allows 60 requests an hour from the
        runner's address, which other people's jobs share. The fetch runs
        code over what it downloads, so it gets the workflow's read-only
        token and never the one that can push."""
        steps = [step for job in load("docs-update.yaml")["jobs"].values() for step in job["steps"]]
        fetch = next(step for step in steps if "docs_updater --all-versions" in step.get("run", ""))
        assert fetch["env"] == {"DOCS_GITHUB_TOKEN": "${{ github.token }}"}

    def test_the_job_that_runs_the_updater_holds_nothing_worth_stealing(self):
        """The updater and its dependencies run over what they download. A
        dependency compromised on PyPI runs there too, and a runner is sent
        every secret its job names, so that job names none and its token can
        only read."""
        workflow = load("docs-update.yaml")
        runs_the_updater = [
            name for name, job in workflow["jobs"].items()
            if any("docs_updater" in step.get("run", "") or "uv sync" in step.get("run", "") for step in job["steps"])
        ]
        assert runs_the_updater == ["sync"]
        assert workflow["jobs"]["sync"]["permissions"] == {"contents": "read"}
        assert "secrets." not in yaml.safe_dump(workflow["jobs"]["sync"])

    def test_the_job_that_can_push_runs_nothing_the_sync_could_have_touched(self):
        publish = load("docs-update.yaml")["jobs"]["publish"]
        scripts = "\n".join(step.get("run", "") for step in publish["steps"])

        assert "secrets.DOCS_SYNC_APP_PRIVATE_KEY" in yaml.safe_dump(publish)
        # Whole words: `set -euo pipefail` is not pip.
        assert re.findall(r"(?<![\w-])(uv|pipx?|python3?|npm|npx|node)(?![\w-])|\.venv", scripts) == []
        assert "git add" not in scripts

    def test_the_job_that_can_push_starts_from_main_and_checks_the_patch(self):
        """Not from a commit the sync job names: its outputs are not trusted
        to choose what is pushed. And its patch is staged by the script that
        refuses anything outside docs/, before any step that holds the secret."""
        steps = load("docs-update.yaml")["jobs"]["publish"]["steps"]
        checkout = next(step for step in steps if "actions/checkout@" in step.get("uses", ""))
        assert checkout["with"]["ref"] == "main"

        staged = next(i for i, step in enumerate(steps) if "scripts/apply_docs_patch.sh" in step.get("run", ""))
        first_secret = next(i for i, step in enumerate(steps) if "secrets." in yaml.safe_dump(step))
        assert staged < first_secret

    def test_tags_by_date_and_does_not_publish_a_release(self):
        script = run_scripts(load("docs-update.yaml"))
        assert "docs-$(date -u +%Y-%m-%d)" in script
        assert "gh release create" not in script

    def test_a_degraded_sync_fails_the_run_after_publishing(self):
        steps = [step.get("name", "") for job in load("docs-update.yaml")["jobs"].values()
                 for step in job["steps"]]
        tag = next(i for i, name in enumerate(steps) if "tag" in name.lower())
        fail = max(i for i, name in enumerate(steps) if "degraded" in name.lower())
        assert fail > tag


class TestPyPIPublish:
    def test_a_version_tag_publishes_and_it_can_be_run_by_hand(self):
        found = triggers(load("publish-pypi.yml"))
        assert found["push"]["tags"] == ["v*"]
        assert "tag" in found["workflow_dispatch"]["inputs"]

    def test_a_docs_tag_does_not_publish(self):
        # A docs tag is main as it stands, not a release. `v*` cannot match
        # `docs-2026-11-17`; this fails if the pattern is ever widened.
        for pattern in triggers(load("publish-pypi.yml"))["push"]["tags"]:
            assert pattern.startswith("v")

    def test_refuses_a_tag_that_is_not_the_project_version(self):
        assert "does not match pyproject.toml version" in text("publish-pypi.yml")

    def test_authenticates_without_a_stored_token(self):
        job = load("publish-pypi.yml")["jobs"]["publish"]
        assert job["environment"] == "pypi"
        assert job["permissions"]["id-token"] == "write"
        assert "password" not in text("publish-pypi.yml")


    def test_a_run_by_hand_finishes_an_upload_that_stopped_part_way(self):
        # PyPI refuses a file it already has. A tag's run stays strict; the
        # retry by hand skips what is there and uploads what is missing.
        steps = load("publish-pypi.yml")["jobs"]["publish"]["steps"]
        publish = next(step for step in steps if "pypi-publish" in step.get("uses", ""))
        assert publish["with"]["skip-existing"] == "${{ github.event_name == 'workflow_dispatch' }}"


class TestBundlePublish:
    def test_a_version_tag_attaches_the_bundle_and_it_can_be_run_by_hand(self):
        found = triggers(load("publish-mcpb.yml"))
        assert found["push"]["tags"] == ["v*"]
        assert "tag" in found["workflow_dispatch"]["inputs"]

    def test_refuses_a_tag_that_is_not_the_project_version(self):
        assert "does not match pyproject.toml version" in text("publish-mcpb.yml")

    def test_checks_out_the_tag_by_its_full_name(self):
        # A bare "v1.1.0" also matches a branch of that name.
        steps = load("publish-mcpb.yml")["jobs"]["build"]["steps"]
        checkout = next(step for step in steps if "actions/checkout" in step.get("uses", ""))

        assert checkout["with"]["ref"].startswith("refs/tags/")

    def test_waits_for_the_pypi_package_before_attaching(self):
        # The bundle installs this version from PyPI. Attached sooner, it
        # would be a download that cannot start.
        steps = load("publish-mcpb.yml")["jobs"]["attach"]["steps"]
        wait = next(i for i, step in enumerate(steps) if "https://pypi.org/pypi/laravel-mcp-companion/" in step.get("run", ""))
        attach = next(i for i, step in enumerate(steps) if "gh release upload" in step.get("run", ""))

        assert wait < attach, [step["name"] for step in steps]

    def test_the_job_that_runs_the_repository_can_only_read_it(self):
        workflow = load("publish-mcpb.yml")

        assert workflow["permissions"] == {}
        assert workflow["jobs"]["build"]["permissions"] == {"contents": "read"}
        assert "github.token" not in str(workflow["jobs"]["build"])

    def test_the_job_that_can_write_runs_nothing_from_the_repository(self):
        job = load("publish-mcpb.yml")["jobs"]["attach"]

        assert job["permissions"] == {"contents": "write"}
        assert job["needs"] == "build"
        assert not [step for step in job["steps"] if "actions/checkout" in step.get("uses", "")]
        scripts = "\n".join(step.get("run", "") for step in job["steps"])
        assert "python" not in scripts and "scripts/" not in scripts

    def test_installs_nothing_to_build_the_bundle(self):
        scripts = run_scripts(load("publish-mcpb.yml"))
        assert "pip install" not in scripts and "npm " not in scripts


class TestRegistryPublish:
    def test_waits_for_the_pypi_package_it_lists(self):
        # The registry checks that each package it is given exists. The PyPI
        # workflow starts on the same tag and may finish later.
        body = text("publish-mcp.yml")
        assert "https://pypi.org/pypi/laravel-mcp-companion/" in body

    def test_stamps_each_package_by_its_registry_and_not_its_position(self):
        body = text("publish-mcp.yml")
        assert ".packages[0]" not in body
        assert 'registryType == "oci"' in body
        assert 'registryType == "pypi"' in body


ALL_WORKFLOWS = sorted(p.name for p in WORKFLOWS.glob("*.y*ml"))


class TestSupplyChain:
    """What a workflow runs with its tokens is whatever its `uses:` lines
    name. A tag such as v5 can be moved to different code by whoever controls
    the action's repository; a commit cannot."""

    @pytest.mark.parametrize("name", ALL_WORKFLOWS)
    def test_every_action_is_pinned_to_a_commit(self, name):
        uses = re.findall(r"^\s*(?:- )?uses:\s*(\S+)(.*)$", text(name), re.MULTILINE)
        for reference, rest in uses:
            action, _, ref = reference.partition("@")
            assert re.fullmatch(r"[0-9a-f]{40}", ref), f"{name}: {action} is pinned to {ref!r}, not a commit"
            assert re.search(r"#\s*v?\d", rest), f"{name}: {action} has no comment naming the version its commit is"

    @pytest.mark.parametrize("name", ALL_WORKFLOWS)
    def test_no_checkout_leaves_its_token_on_disk(self, name):
        for job in load(name)["jobs"].values():
            for step in job["steps"]:
                if "actions/checkout@" in step.get("uses", ""):
                    assert step.get("with", {}).get("persist-credentials") is False, f"{name}: {step.get('name')}"

    def test_dependabot_keeps_the_pins_current(self):
        """A pinned commit never moves, so something has to propose the next one."""
        config = yaml.safe_load((WORKFLOWS.parent / "dependabot.yml").read_text(encoding="utf-8"))
        ecosystems = {update["package-ecosystem"] for update in config["updates"]}
        assert {"github-actions", "docker"} <= ecosystems

    def test_dependabot_does_not_propose_a_different_python_for_the_image(self):
        """Its first proposal was 3.12 to 3.15, which cannot build from the
        lockfile. The Python version changes with uv.lock and CI, by hand."""
        config = yaml.safe_load((WORKFLOWS.parent / "dependabot.yml").read_text(encoding="utf-8"))
        docker = next(update for update in config["updates"] if update["package-ecosystem"] == "docker")
        python = next(rule for rule in docker["ignore"] if rule["dependency-name"] == "python")
        assert set(python["update-types"]) == {"version-update:semver-major", "version-update:semver-minor"}

    def test_the_registry_publisher_is_a_named_release_with_a_checked_digest(self):
        install = next(
            step for step in load("publish-mcp.yml")["jobs"]["publish"]["steps"]
            if step.get("name") == "Install mcp-publisher"
        )
        script = install["run"]
        assert re.fullmatch(r"v\d+\.\d+\.\d+", install["env"]["PUBLISHER_VERSION"])
        assert re.fullmatch(r"[0-9a-f]{64}", install["env"]["PUBLISHER_SHA256"])
        assert "releases/download/${PUBLISHER_VERSION}/mcp-publisher_linux_amd64.tar.gz" in script
        assert "releases/latest/" not in script
        assert "| tar" not in script, "the archive must be checked before it is unpacked"
        assert script.index("sha256sum --check") < script.index("tar x")

    def test_the_image_build_refreshes_the_os_packages_on_every_run(self):
        """The Dockerfile upgrades Alpine's packages. With the build cache,
        that step would run once and be reused until the base image changed."""
        build = next(
            step for step in load("release.yaml")["jobs"]["image"]["steps"]
            if "docker/build-push-action" in step.get("uses", "")
        )
        # The run id alone is the same when a failed run is run again.
        assert "OS_PACKAGES_REFRESH=${{ github.run_id }}-${{ github.run_attempt }}" in build["with"]["build-args"]


def test_no_workflow_still_points_at_harness():
    for path in WORKFLOWS.glob("*.y*ml"):
        assert "harness" not in path.read_text(encoding="utf-8").lower(), path.name
