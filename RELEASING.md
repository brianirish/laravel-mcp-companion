# Releasing

How a version gets from `main` to users, and the conditions for tagging 1.0.0.

Builds run in GitHub Actions. The workflows are in `.github/workflows/`:

| Workflow | File | Started by |
|----------|------|------------|
| CI | `ci.yaml` | every pull request and every push to `main` |
| CodeQL | `codeql.yaml` | every pull request, every push to `main`, and weekly |
| Docs update | `docs-update.yaml` | a schedule, nightly |
| Release image | `release.yaml` | a `vX.Y.Z` or `docs-*` tag |
| Publish to MCP Registry | `publish-mcp.yml` | a `vX.Y.Z` tag |
| Publish to PyPI | `publish-pypi.yml` | a `vX.Y.Z` tag |
| Publish bundle | `publish-mcpb.yml` | a `vX.Y.Z` tag |
| Docs sync watch | `docs-sync-watch.yml` | a schedule, daily |

Each can also be started from the Actions tab, or with `gh workflow run`.
GitHub may start a scheduled workflow late: the sync is scheduled for 00:17
UTC, and its first run began six hours after that.
The nightly sync pushes as a GitHub App: its id is in the repository variable
`DOCS_SYNC_APP_ID` and its private key in the secret
`DOCS_SYNC_APP_PRIVATE_KEY`. The app is installed on this repository only,
with write access to contents and pull requests and nothing else. It is not
an administrator, so the rulesets on `main` apply to it. When the key is
revoked, or the app is uninstalled or loses a permission, the sync fails in
its first job and says so. To replace the key, generate a new one on the app's
settings page, store it with `gh secret set DOCS_SYNC_APP_PRIVATE_KEY < key.pem`,
and delete the old key there.

The repository refuses a workflow that names an action by tag and not by
commit (Settings, Actions, General), and the workflows' own token cannot
approve a pull request.

The sync is three jobs so that the key is never on a machine that runs the
updater. `sync` installs the dependencies and fetches, with a token that can
only read, and hands a patch to `publish`. `publish` holds the key and runs
only git, gh and `scripts/apply_docs_patch.sh`, which refuses a patch that
changes anything but regular files under `docs/`.

## The image, the registry entry and the PyPI package

Publishing a GitHub release creates a `vX.Y.Z` tag on `main`. The tag starts
four things:

- **The Docker image.** The Release image workflow builds
  `ghcr.io/brianirish/laravel-mcp-companion:vX.Y.Z` for amd64 and arm64, and
  fails if the published image is missing either platform. If
  `vX.Y.Z` is the newest stable version, the same image is pushed as
  `:latest`. A release candidate (`v1.0.0-rc1`) or a patch to an older line
  does not move `:latest`.
- **The PyPI package.** `.github/workflows/publish-pypi.yml` builds the wheel,
  checks that it runs from a clean environment, and uploads it. It signs in
  through a trusted publisher on pypi.org that names this repository, that
  workflow file and the `pypi` environment, so no token is stored. PyPI never
  accepts the same file twice, so a published version cannot be replaced. If
  the run fails, start the workflow by hand from the tag
  (`gh workflow run publish-pypi.yml --ref vX.Y.Z -f tag=vX.Y.Z`). The `pypi`
  environment accepts a run only from a `v*` tag, and waits for a maintainer
  to approve it, so a run started from `main` is refused. A run started by hand
  uploads whichever of the wheel and the source distribution PyPI does not
  have, so it also finishes an upload that stopped after the first file.
  "Re-run failed jobs" on the tag's own run does not: it fails on the file
  that is already there.
- **The MCP Registry entry.** `.github/workflows/publish-mcp.yml` waits for
  that image and that package, and publishes `server.json`, which lists both.
  It runs a named release of the registry's `mcp-publisher`, checked against
  a digest. If the registry stops accepting that release, the workflow file
  says how to move to a newer one.

- **The Claude Desktop bundle.** `.github/workflows/publish-mcpb.yml` runs
  `scripts/build_mcpb.py` and attaches `laravel-mcp-companion-X.Y.Z.mcpb` to
  the release. The bundle holds no code and no documentation: it tells the
  client to install that version from PyPI with uv and start it. So the
  workflow waits for the PyPI package before it attaches the file, and the
  bundle's first start needs the network. It asks for one Python, the
  oldest `pyproject.toml` allows, because given a range Claude Desktop's uv
  downloads the newest, and a dependency without a built wheel for it is
  compiled from source. Its icon is `assets/icon.png`, which is
  `laravel_mcp_companion/icon.svg`, the icon the server sends to clients,
  drawn at 512 pixels; if the SVG changes, draw it again with
  `magick -background none -density 384 laravel_mcp_companion/icon.svg -resize 512x512 -strip PNG32:assets/icon.png`.
  Everything else in it
  comes from `pyproject.toml`, so there is no version to write for it. The job that
  builds it can only read the repository, and the job that attaches it runs
  none of the repository's code. To attach it to a release by hand:
  `gh workflow run publish-mcpb.yml -f tag=vX.Y.Z`.

The workflows name every action by commit. Dependabot opens a pull request,
weekly, when an action or the Docker base image has a newer version.

Between releases, the nightly documentation sync tags `docs-YYYY-MM-DD` on
`main` (a second sync on the same day is tagged `docs-YYYY-MM-DD-HHMM`). The
Release image workflow builds that tag as the newest stable release's code with that
night's `docs/`, and pushes it as `:latest`. So `:latest` is always
released code. Nightly documentation is not published to PyPI: a `pip`
or `uvx` install has the documentation of its release until its user updates
it.

## Steps

1. **Bring the documentation up to date.** Let the nightly sync run, or run
   the Docs update workflow, so the release image does not carry stale docs.
2. **Open a release pull request** that changes:
   - `pyproject.toml`: `version`. This is the one place the version is
     written for the code; `SERVER_VERSION` is read from it.
   - `uv.lock`: run `uv lock`.
   - `server.json`: `version`, the tag in the image `identifier`, and the
     `version` of the PyPI package.
   - `README.md`: the `## Features (vX.Y.Z)` heading.
   - `OPERATIONS.md`: the version tag in the image tag table.
   - `ROADMAP.md`: the `## Current Version: vX.Y.Z` line.
   - `CHANGELOG.md`: rename `Unreleased` to the version and date, add a new
     empty `Unreleased`, and update the compare links at the bottom.
   - `API.md`: run `python scripts/generate_api_reference.py`.

   `tests/unit/test_version_consistency.py` fails if `server.json`, the
   README heading or the ROADMAP line disagrees with `pyproject.toml`, or if
   the version is behind the newest tag or more than one release ahead of it.
   `tests/unit/test_api_reference.py` fails if `API.md` is stale. Nothing
   checks the changelog, the lockfile, or the image tag table in
   `OPERATIONS.md`, which names the version in one row.
3. **Merge it** once CI passes.
4. **Publish the GitHub release** for `vX.Y.Z` targeting `main`, with notes
   taken from the changelog.
5. **Check** that the Release image, PyPI, registry and bundle workflows succeeded,
   and that `docker run --rm ghcr.io/brianirish/laravel-mcp-companion:vX.Y.Z --help`
   and `uvx laravel-mcp-companion@X.Y.Z --help` work. The registry lists the
   new version as its latest when this prints it:

   ```bash
   curl -s 'https://registry.modelcontextprotocol.io/v0/servers?search=laravel-mcp-companion&version=latest' \
     | python3 -c 'import json,sys; print(*[s["server"]["version"] for s in json.load(sys.stdin)["servers"]])'
   ```

Both the version build and a nightly docs build push `:latest`, and whichever
finishes last keeps it. Both use the release's code, so the result should be
the same either way. If the two tags were pushed within a few minutes of each
other, check that `:latest` reports the new version (`/healthz` over HTTP, or
the `initialize` response). If it does not, run the Release image workflow by
hand with the version tag.

## Cutting a release candidate

A release candidate goes through the steps above. Only `rcN` is supported;
the version test rejects alpha, beta, dev and post versions. Two things
differ from a final release.

**The version is written in two forms.** PyPI takes `1.0.0rc1`. The git tag,
the image tag and the MCP Registry take the hyphenated form.

| Where | What it holds for 1.0.0 rc1 |
|-------|-----------------------------|
| `pyproject.toml` `version` (and so `uv.lock`, `SERVER_VERSION`, `/healthz`, the `initialize` response) | `1.0.0rc1` |
| `server.json` `version` | `1.0.0-rc1` |
| `server.json` image `identifier` | `ghcr.io/brianirish/laravel-mcp-companion:v1.0.0-rc1` |
| `server.json` PyPI package `version` | `1.0.0rc1` |
| `README.md` heading | `## Features (v1.0.0-rc1)` |
| `ROADMAP.md` line | `## Current Version: v1.0.0-rc1` |
| `OPERATIONS.md` image tag table | `:v1.0.0-rc1` |
| `CHANGELOG.md` heading | `## [1.0.0-rc1] - YYYY-MM-DD` |
| The git tag and the GitHub release | `v1.0.0-rc1` |

`tests/unit/test_version_consistency.py` checks the `pyproject.toml`,
`server.json`, README and ROADMAP rows. From a final release it accepts the
first candidate of the next patch, minor or major version (`0.15.1` to
`0.15.2rc1`, `0.16.0rc1` or `1.0.0rc1`). From a candidate it accepts the next
candidate or the final version (`1.0.0rc1` to `1.0.0rc2` or `1.0.0`). It
fails on a skipped candidate, and on a `v*` tag that is neither `vX.Y.Z` nor
`vX.Y.Z-rcN`.

The PyPI workflow compares the tag with `pyproject.toml` after removing the
hyphen, and the registry workflow writes each form into `server.json` from
the tag, so both accept `v1.0.0-rc1` as it is.

**Tick "Set as a pre-release" when publishing the GitHub release.** No
workflow reads that box. It keeps GitHub's "Latest" label on the last final
release.

What a candidate does not change:

- `:latest` stays on the newest final release. The candidate's image is
  pushed as `:v1.0.0-rc1` only, and the nightly `docs-` builds keep using the
  newest final release's code (`scripts/release_tree.sh`, tested in
  `tests/unit/test_release_tree.py`).
- `pip install laravel-mcp-companion` and `uvx laravel-mcp-companion` keep
  installing the newest final release. pip and uv leave a pre-release out
  unless it is asked for: `uvx laravel-mcp-companion@1.0.0rc1`, or
  `pip install laravel-mcp-companion==1.0.0rc1`.

The MCP Registry is the exception. It has no notion of a pre-release and
marks the candidate as the server's latest version, so anything that reads
the latest registry entry gets the `:v1.0.0-rc1` image and the `1.0.0rc1`
PyPI package until the final release is published. A version cannot be
published to the registry twice, so the only way past a candidate with a
broken entry is the next candidate.

In step 5, check `docker run --rm ghcr.io/brianirish/laravel-mcp-companion:v1.0.0-rc1 --help`
and `uvx laravel-mcp-companion@1.0.0rc1 --help`, and that `:latest` still
reports the last final version.

The final release after a candidate is an ordinary release: `1.0.0` in
`pyproject.toml`, `v1.0.0` as the tag.

## Conditions for tagging 1.0.0

1.0.0 was tagged on 2026-12-07. These were its conditions, kept as the record
of what was checked. One was not met as written, and is marked.

- [x] 0.15 has been released and used, and nothing in
      `tests/protocol/contract.json` needs to change. A change after this
      point is a 2.0. 0.15.0 was released on 13 November and 0.15.1 on 17
      November; the contract file did not change between 0.15.0 and 1.0.0.
- [x] The nightly sync has run green for seven consecutive nights: every
      source `ok` in the sync report, and nothing under "Needs attention".
      The report is in the body of each night's documentation pull request,
      and `python -m laravel_mcp_companion.docs_updater --sync-report` prints
      it. Seen for the scheduled runs of 14 to 20 November 2026. This was 14
      nights until 2026-11-20, when both alarms had been seen to work: a sync
      that breaks after the release is now reported within a day.
      **Not met on the day of the release.** The sync stayed green until 29
      November, then failed every night from 30 November to 6 December: first
      GitHub's request limit, then pages Laravel added that the curated tables
      did not cover, and a learning source whose site had gone. All three were
      repaired, and the sync of 7 December was green. 1.0.0 was tagged after
      that one night, by the maintainer's decision, so that the security fixes
      made since the candidate reached `:latest` and `pip install`.
- [x] `pytest`, `pytest -m e2e --no-cov` and `pytest -m bench --no-cov` pass
      on `main`. The plain `pytest` run includes the tests marked `corpus`,
      which compare the curated tables with the documentation in `docs/`.
      CI runs all three on every push to `main`, and the release pull
      request runs them again.
- [x] `docker run` works on amd64 and arm64 from the published image, over
      stdio and over HTTP. Checked on 2026-11-20 with `:v1.0.0-rc1`: on each
      platform the container reported its architecture, and over stdio and
      over HTTP (`--transport http`, with `/healthz` answering) it listed its
      tools, answered a search and returned a section.
- [x] `pip install laravel-mcp-companion` and `uvx laravel-mcp-companion` work
      from PyPI, offline once installed. Checked on 2026-11-20 with
      `1.0.0rc1` through pip and `uvx laravel-mcp-companion@1.0.0rc1`, and
      with `0.15.1` through plain `uvx`. Each was installed while online,
      then started under
      `sandbox-exec -p '(version 1)(allow default)(deny network*)'` (macOS),
      where it listed its 12 tools, answered a search and returned
      `queues.md`.
- [x] Both alarms have been seen to work: the email GitHub sends when a
      Docs update or Release image run fails, and the issue
      `.github/workflows/docs-sync-watch.yml` opens when no `docs-` tag has
      appeared for four days. Both were seen on 2026-11-20. A Release image
      run given a tag that does not exist failed, and the email arrived. A
      watch run fed an old tag opened #539, and the next run on `main` closed
      it.
- [x] The support window in [VERSIONING.md](VERSIONING.md) is confirmed.
      Confirmed on 2026-11-18.
- [x] The README makes no claim a test or a command in this file does not
      back. Checked on 2026-11-20 (#540, #541): claims that were wrong were
      corrected, claims about other clients were cut, and the rest are
      tested, most of them in `tests/unit/test_readme_claims.py`. Check
      again if the README changes.

A release candidate, `v1.0.0-rc1`, let people try the frozen surface while
the conditions above were being met. It got its own image tag and did not
move `:latest`.
