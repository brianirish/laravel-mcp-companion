# Changelog

All notable changes to this project are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and
this project follows [Semantic Versioning](https://semver.org). From 1.0.0,
[VERSIONING.md](VERSIONING.md) says what a version number promises. The `0.x`
releases came before that promise: **their breaking changes shipped in minor
releases**, and each is called out below.

Releases before v0.10.0 predate this file; see the
[GitHub releases page](https://github.com/brianirish/laravel-mcp-companion/releases)
for their notes. Documentation-sync snapshots are tagged `docs-YYYY-MM-DD` and are
not releases — they do not appear here.

`v0.10.1` is absent deliberately: it was cut by the documentation cron shortly
before that pipeline stopped consuming semantic versions. It points at a
docs-only commit and contains no code change.

## [Unreleased]

## [1.1.1] - 2027-01-01

Two corrections to 1.1.0. The tools, their arguments and their results are
unchanged, and `tests/protocol/contract.json` is the one 1.0.0 shipped.

### Changed
- **The bundle's icon is the server's own.** The 1.1.0 bundle carried a
  different drawing from the icon the server sends to clients. It now carries
  that icon, `laravel_mcp_companion/icon.svg`, drawn as a PNG, so Claude
  Desktop shows the same one before and after the install. The bundle is
  6 KB, down from 26.

### Fixed
- **No `SyntaxWarning` when the server starts.** 1.1.0 printed
  `SyntaxWarning: invalid escape sequence '\F'` to standard error the first
  time `docs_updater.py` was compiled, which in the Docker image is every
  start. It came from a backslash in a docstring and changed nothing the
  server does. The lint step now rejects an invalid escape sequence, and a
  test compiles every module with warnings as errors.

## [1.1.0] - 2027-01-01

Pest's documentation, and a file that installs the server in Claude Desktop.
The twelve tools, their arguments and their results are unchanged:
`tests/protocol/contract.json` is the one 1.0.0 shipped.

### Added
- **Pest's documentation.** The 48 pages of pestphp.com's documentation are
  held with the other package docs, searched by `search_laravel_docs` and
  read through `laravel-package://pest/<page>.md`. They are read from the
  index the site publishes, so a new page or a new major version is picked up
  by the nightly sync. The catalog entry for Pest now links to its
  installation page and not to the framework's testing page. Sample terminal
  output, which the site serves as HTML, is saved as plain code blocks.
- **A bundle for Claude Desktop.** Each release, from this one, has a
  `laravel-mcp-companion-X.Y.Z.mcpb` file attached. Opening it in Claude
  Desktop installs the server with no configuration file to edit. The bundle
  is 28 KB, most of it an icon: it has Claude Desktop install that version
  from PyPI with uv, on Python 3.12, so installing needs the network.
  `scripts/build_mcpb.py` builds it.

### Changed
- **Pages read from a site's index are tidied as they are saved.** A link to
  the same site by path (`/docs/hooks`) now names the site, so it leads
  somewhere from a client. A page with a title and `###` headings only has
  its headings raised a level, because search splits a page at `##` and such
  a page was one section: Pest's list of ninety expectations was ranked and
  read as a single 29 KB section. This applies to every source read from an
  index, so Inertia's links and a few of Nova's pages changed with it.
- **Search ranking is scored in CI** against 69 questions with known
  answers, in `tests/eval/`. The right page is the first result for 67% of
  them and in the first three for 83%. A change that lowers the scores fails.
- **CodeQL runs from a workflow in the repository**, `codeql.yaml`, and no
  longer from GitHub's default setup. The rulesets on `main` wait for its
  result on every pull request, and from 22 December default setup stopped
  starting on the nightly documentation pull requests, so the sync could not
  merge. The same two languages are analysed with the same query suite.

## [1.0.1] - 2026-12-20

One fix, to the updater. The tools, their arguments and their results are
unchanged, and `tests/protocol/contract.json` is the one 1.0.0 shipped. The
package on PyPI carries the documentation as it stood on the release date.

### Fixed
- **Inertia's documentation updates again.** Inertia's documentation moved
  under laravel.com on about 9 December: `inertiajs.com/docs/llms.txt`
  redirects to `laravel.com/inertia/docs/llms.txt`, and that index links its
  pages by path (`/inertia/docs/3.x/routing.md`) and not by full address.
  1.0.0 accepted only full addresses, so an update found no Inertia pages
  and kept the copy it had. The updater now reads Inertia from laravel.com,
  and resolves each link in an index against the index's own address before
  it checks where the link points. A link to another host or another path is
  still refused. Every other source that is read from an index yields the
  same pages as before.

### Changed
- **`inertiajs.com` is no longer a host a redirect may lead to** during an
  update, as nothing is fetched from it now.

### Documentation
- VERSIONING.md, the note at the top of this file and the roadmap no longer
  describe 1.0.0 as still to come.

## [1.0.0] - 2026-12-07

The first stable release. The twelve tools, their arguments and their results
are the ones 0.15 introduced and 1.0.0-rc1 carried: `tests/protocol/contract.json`
has not changed since 0.15.0. From here that surface changes only as
[VERSIONING.md](VERSIONING.md) says.

What is new since the candidate is two security reviews, on 23 November and
7 December. Nothing they changed alters a tool's arguments or results. What a
client or an operator can now be refused that it could not before is under
Changed, and one documentation source is under Removed.

### Security
- **A redirect during an update is followed only over https, and only to GitHub
  or a documentation site.** A compromised site could redirect a page fetch to
  an address only the server can reach, such as a cloud metadata service, and
  the answer was stored as a documentation page and returned by the read and
  search tools.
- **Fetched pages and archives have size limits**: 20 MB for a page, 100 MB for
  an archive, and 200 MB for what an archive unpacks to. A 300 KB archive could
  unpack to 300 MB.
- **An update of a Laravel version replaces its pages in one step.** The old
  pages were deleted before the new ones were copied, so a copy that failed
  left the version empty. A failed update also left its download in the
  temporary directory.
- **`/metrics` counts a call to a tool that does not exist as
  `tool="unknown"`**, and escapes label values. Each invented name was kept for
  the life of the process, and a name containing a quote and a newline could
  write its own metric lines.
- **Patterns that fetched text and tool arguments are matched against no longer
  take quadratic or cubic time.** Six kilobytes of unclosed brackets held one
  of them for 51 seconds, and `re` holds the interpreter lock while it matches,
  so the whole server stopped answering.
- **The `laravel-external://` resource refuses a service directory that is a
  symlink**, as the tools, search and the other resources already did.
- **Starting the server no longer deletes a `docs` folder it did not make.**
  With `LARAVEL_MCP_COMPANION_HOME` pointed at a project directory, the
  project's own `docs` folder was replaced by the Laravel documentation.
- **The Docker image upgrades Alpine's packages when it is built** and no longer
  carries the base image's pip. The 0.15.1 image as rebuilt on 6 December had
  36 known vulnerabilities, one critical, in zlib, OpenSSL, krb5 and others.
  The 1.0.0 image has three, in musl, sqlite and busybox, none with a fix
  published for Alpine 3.24.
- **The workflows name every action by commit**, and the MCP Registry publisher
  by release and checksum. Dependabot proposes updates to the pins and to the
  base image.
- **Dependencies with advisories published in November and December are
  updated**: fastmcp 3.4.13 (the lowest version now accepted), authlib 1.9.11,
  pydantic 2.14.4, soupsieve 4.1.4, websockets 17.4 and PyYAML 6.0.4. Most of
  these advisories were published on each project's own repository and were not
  yet in the GitHub Advisory Database, so pip-audit and Dependabot did not
  report them. None was reachable as the server is configured: authlib is used
  only by a FastMCP OAuth proxy the server does not run, the fastmcp fixes are
  in gateway and client code, and soupsieve's slow selectors are not ones the
  updater uses.
- **The nightly sync no longer runs the updater on the machine that holds the
  token it pushes with.** A dependency compromised on PyPI would have run
  beside a token that can push to `main` and create a release tag. The fetch
  now runs in a job with no secret and a read-only token, and hands a patch to
  a second job, which runs no project code and refuses a patch that changes
  anything but regular files under `docs/`. That second job now pushes as a
  GitHub App that can write this repository's contents and pull requests and
  nothing else, in place of a personal access token.
- **Resource URIs are held to the 1,000-character limit tool arguments are.**
  Resolving a path takes time quadratic in its length, and the three resource
  schemes did not go through the tool wrapper: over HTTP one long `laravel://`
  URI held a worker thread for seconds, and a few dozen at once held them all.
  An over-long part is now refused before any path is resolved.
- **A malformed `DOCS_GITHUB_TOKEN` is not sent, and not repeated.** A token
  read from a file with two lines held a line break. http.client refused the
  header with an error quoting the whole token, which reached the log and the
  result of `update_laravel_docs`. Such a token is now left out, with a warning
  that does not include it.
- **Searches that arrive while an index is being built wait for that build**
  instead of each building their own copy. Forty concurrent searches on a cold
  index held about 2 GB.
- **The outline of a page is no longer slow on a heading line that holds
  nothing but spaces.** The heading pattern went quadratic on one, and holds
  the interpreter lock while it matches: 60,000 spaces in a fetched page stalled
  every request for five seconds.
- **What one documentation site can cost an update is bounded.** A source may
  list at most 1,000 pages and write at most 100 MB in a sync, and an HTML page
  over 2 MB, or nested more than 200 elements deep, is not parsed. The walks
  over a parsed page no longer take time quadratic in its size: a page of a few
  hundred kilobytes held one of them for almost five minutes, which in the
  nightly job is long enough to fail every source's sync.
- **With `--auth-jwks-uri`, a token must say when it expires.** FastMCP checks
  `exp` only when a token has one, so a signed token with no expiry was good
  for ever, and it does not read `nbf`. A token with no `exp`, or with an `nbf`
  more than 30 seconds away, is now refused.

### Changed
- **`--transform-mode code` over HTTP needs authentication.** Its `execute`
  tool runs code for any client that can reach the port. The server used to
  start with a warning; it now stops with an error unless `--auth-jwks-uri` or
  `AUTH_STATIC_TOKENS` is set. Over stdio nothing changes.
- **`update_laravel_docs` is off on an HTTP server with no authentication.** It
  stays listed and answers with `update_failed`. Start the server with
  `--allow-updates` (or `ALLOW_UPDATES=true`), or configure authentication, to
  turn it on. Over stdio nothing changes.
- **One update runs at a time.** A second call while one is running gets
  `update_failed`.
- **A string argument longer than 1,000 characters, or a list longer than 100
  items, is refused with `invalid_argument`.**

### Added
- **`DOCS_GITHUB_TOKEN`: a GitHub token for the updater's API requests.**
  Without one GitHub allows 60 an hour from one address, and the nightly sync
  ran on a runner whose address had none left: five Laravel versions went
  unchecked and the run failed. The token is sent to `api.github.com` only, and
  a `GITHUB_TOKEN` already in the environment is not used. The nightly sync
  now sets it.
- **Laravel 13.x's new AI pages are curated.** `ai-getting-started`,
  `agent-kit` and `converse` now have a difficulty, sit in the `ai` category,
  and are reached by needs such as "add ai", "agent starter kit", "chat bot",
  "slack bot" and "telegram bot". The nightly sync brought them in on 1
  December, and CI on main had failed the curation audit since.

### Removed
- **The `laravel-bootcamp` learning source (Laravel Learn).** laravel.com/learn
  now redirects to Laravel's YouTube channel, which the updater refuses to
  follow. The source last synced on 1 December, and the nightly sync has
  reported it as degraded since. Its 23 saved pages are gone from
  `docs/learning_resources/`, so search no longer returns them, and reading a
  `laravel-bootcamp/...` file gets `not_found`. The Laracasts topic index is
  now the only learning source. No tool's arguments or result shape change.

## [1.0.0-rc1] - 2026-11-18

The first release candidate for 1.0.0. It changes no tool, argument or result
field from 0.15. `:latest`, `pip install laravel-mcp-companion` and
`uvx laravel-mcp-companion` stay on 0.15.1; ask for the candidate by name:
`uvx laravel-mcp-companion@1.0.0rc1`, or the image tag `:v1.0.0-rc1`.

### Added
- **The package is on PyPI**, from 0.15.1: `uvx laravel-mcp-companion` or
  `pip install laravel-mcp-companion`. The README gives both the `uvx` and the
  Docker way to add the server to a client.
- **Install links in the README** for Cursor, VS Code and VS Code Insiders. Each
  adds the `uvx` server. `scripts/install_links.py` produces them, and a test
  decodes the ones in the README and checks the configuration they carry.

### Changed
- The support window in `VERSIONING.md` is confirmed and no longer marked as
  a proposal: the newest release gets fixes, and after a new major the
  previous one gets security fixes for six months.
- The one-line description in the MCP Registry entry and on PyPI says what the
  server holds: every Laravel version from 6.x to 13.x, kept on the machine.
  Both take effect at the next release.
- A `vX.Y.Z` tag now publishes to PyPI as well as building the image; the
  PyPI workflow was run by hand before. The MCP Registry entry lists the PyPI
  package beside the image, starting with the next release, and the registry
  workflow waits for both before it publishes.
- The version checks accept a release candidate: `X.Y.ZrcN` in
  `pyproject.toml`, tagged `vX.Y.Z-rcN`. `RELEASING.md` says which form each
  file holds.

### Fixed
- `/.well-known/mcp/server.json` wrote the project version into the image tag
  and the registry version as it stood. For a release candidate that gave
  `:v1.0.0rc1`, a tag no image has. It now gives `1.0.0-rc1` and
  `:v1.0.0-rc1`, and sets the PyPI package's version to the running version.

## [0.15.1] - 2026-11-17

### Added
- **Documentation updates on an installed package are kept.** Updates used to
  be written into the package directory, where a reinstall or an upgrade
  replaced them and some environments could not write at all. An install
  from a wheel (`pip`, `uvx`) now serves and updates a copy in a per-user
  directory: `~/Library/Application Support/laravel-mcp-companion/docs` on
  macOS, `~/.local/share/laravel-mcp-companion/docs` on Linux and
  `%LOCALAPPDATA%\laravel-mcp-companion\docs` on Windows, or wherever
  `LARAVEL_MCP_COMPANION_HOME` points. The copy is made from the bundled
  documentation at first start, which covers updates made with
  `--update-docs` and with the `update_laravel_docs` tool alike, and is made
  again when an upgrade ships newer documentation than it holds. Where the
  directory cannot be written, the bundled copy is served. An explicit
  `--docs-path`, the Docker image and a clone behave as before.
  `platformdirs` is now a declared dependency; it was already installed
  through FastMCP.

### Documentation
- The README is cut to what the server is, what it holds, how to install it
  and what its tools do. Options, tool listing modes, keeping the
  documentation current, running over HTTP and the output format are in the
  new [OPERATIONS.md](OPERATIONS.md); development setup is in
  CONTRIBUTING.md.

### Fixed
- **The Docker image is published for arm64 again.** Every image from the end
  of January 2026 through v0.15.0 was linux/amd64 only, so it ran under
  emulation on Apple Silicon and other arm64 machines. The build step named
  both platforms and built one. The release workflow now builds both, and
  fails if the published image is missing either.

### Changed
- **CI, the nightly documentation sync and the image build run in GitHub
  Actions again**, where they ran until January 2026. The workflows are
  `ci.yaml`, `docs-update.yaml` and `release.yaml` in `.github/workflows/`,
  and the `.harness/` directory is removed. What they do is unchanged: the
  same checks, the same sync and health report, the same `docs-YYYY-MM-DD`
  tags, and `:latest` built from released code. The nightly sync is scheduled
  for 00:17 UTC, not 00:00. GitHub may start a scheduled run late; the first
  one began six hours after its time.
- The image build can be run by hand for an existing tag, with or without
  pushing, and the sync can be run by hand as a dry run that fetches and
  reports without publishing.

## [0.15.0] - 2026-11-13

The breaking release before 1.0. It replaces the 26 tools with 12 that have
schemas, structured errors and a recorded contract; makes the project an
installable Python package with the documentation inside; adds Laravel Cloud,
Nightwatch and Herd; refreshes the hand-written catalog; and changes what the
`:latest` image contains. [MIGRATING.md](MIGRATING.md) lists what to change
when upgrading, and [API.md](API.md) documents the new surface.

### Breaking: the tool surface is 12 tools, down from 26

Every tool now declares an output schema and returns structured content that
satisfies it, with text for a model to read beside it. Before, 5 of 26 did.
`tests/protocol/contract.json` records every name, input schema and output
schema, and a test fails when the served surface differs from it.

| Before | Now |
|--------|-----|
| `search_laravel_docs` | `search_laravel_docs`. `include_external` is gone; use `sources`. `limit` (1 to 20) is new. Each result has a `section` in place of `anchor` |
| `search_external_laravel_docs` | `search_laravel_docs` with `sources: ["services"]` |
| `search_laravel_learning_resources` | `search_laravel_docs` with `sources: ["learning"]` |
| `find_laravel_docs_for_need` | `search_laravel_docs`. The need table now informs the one search: a recognised task is reported in `matched_needs` and its pages are favoured |
| `read_laravel_doc_section` | unchanged arguments; structured content is new |
| `read_laravel_doc_content` | unchanged, plus `mode` |
| `get_doc_structure` | `read_laravel_doc_content` with `mode: "outline"` |
| `list_laravel_docs` | `list_laravel_docs`. `version` is now `name`, which also takes a service, package or learning source; `source` filters by kind |
| `list_laravel_services` | `list_laravel_docs` with `source: "services"` |
| `list_laravel_learning_resources` | `list_laravel_docs` with `source: "learning"` |
| `laravel_docs_info` | same name; reports every service, package and learning source as well as the framework docs |
| `compare_laravel_versions` | unchanged arguments; the per-version commit metadata is in `laravel_docs_info` now |
| `update_laravel_docs` | `update_laravel_docs` with `scope: "core"` (the default) |
| `update_external_laravel_docs` | `update_laravel_docs` with `scope: "services"` and `names` |
| `get_laravel_package_info` | `get_laravel_package` with `name` |
| `get_laravel_package_categories` | `get_laravel_package` with `category` |
| `get_features_for_laravel_package` | `get_laravel_package` with `name`; see `features` |
| `get_related_laravel_packages` | `get_laravel_package` with `name`; see `related` |
| `get_laravel_package_recommendations` | `recommend_laravel_packages` |
| `get_laravel_service_info` | same name; reports what this server holds for the service |
| `get_laravel_learning_path` | unchanged |
| `list_laravel_learning_paths` | `get_laravel_learning_path` with no `path_name` |
| `browse_docs_by_category` | same name; `category` is optional and `difficulty` is new |
| `list_laravel_categories` | `browse_docs_by_category` with no arguments |
| `get_laravel_content_by_difficulty` | `browse_docs_by_category` with `difficulty` |
| `verify_laravel_feature` | removed. It matched a feature name against file names and told the model to trust the answer over its own knowledge, so "websockets" came back as not found while Broadcasting and Reverb exist |

The three prompts (`laravel-authentication-setup`, `find-payment-solution`,
`laravel-forge-deployment`) are removed. They were fixed strings naming tools
that did not exist.

**Errors.** A tool that cannot do what was asked returns a result marked
`isError` with `{"error": {"code", "message", "details"}}`, where `code` is one
of `invalid_argument`, `unknown_version`, `not_found`, `access_denied`,
`update_failed` or `internal`. Errors used to be an `error` key inside an
ordinary result, or a line of prose. Finding nothing is not an error: a search
with no hits returns `count: 0`.

**Read tools return markdown.** The text of `read_laravel_doc_section` and
`read_laravel_doc_content` is the page's markdown, as before. Their structured
content carries the same text with the file, version and section named.

**Two tools are experimental.** `get_laravel_learning_path` and
`browse_docs_by_category` answer from hand-kept tables. They are shipped and
tested, and tagged `experimental`: their shape may change in a minor release.

### Curated content refreshed, and audited in CI

The package catalog, need table, learning paths, difficulty map and categories
are hand-written and had not been revised since they were first added.

- **Catalog: 42 entries, up from 22.** Added Laravel Cloud, Nightwatch, Herd,
  Sail, the starter kits, Pest, Dusk, Reverb, Pulse, Pennant, Folio, Pint,
  Prompts, Filament, and the AI packages (AI SDK, Boost, MCP).
- **Legacy flags.** Vapor, Envoyer, Homestead, Valet, Breeze, Jetstream and
  Volt are kept for people maintaining older applications and marked `legacy`,
  most with a `superseded_by`. A legacy package's match counts for half in
  `recommend_laravel_packages`, so "deploy my application" leads with Cloud
  and Forge.
- **Corrections.** Octane names FrankenPHP beside RoadRunner and Swoole.
  Socialite lists X and Slack, not Twitter. Scout names Typesense and the
  database engine.
- **Dead references repaired.** 23 need mappings, the `getting-started`
  learning path, nine difficulty entries and eleven category keywords pointed
  at pages that no longer exist. Five needs that pointed only at Nova are
  removed; admin panels are found by searching services and packages.
- **Category keywords match by name, not by substring.** "ai" selects `ai` and
  `ai-sdk`; it used to select `mail` and `container` as well.
- **A recognised task keeps a place in search results.** When the query names
  a task from the need table, the best of the pages it points at is always on
  the result page.
- **Every framework page is mapped.** 35 pages were in no category, 20 had no
  difficulty and 42 were reached by no need or learning path, among them `ai`,
  `ai-sdk`, `boost`, `mcp`, `folio`, `concurrency`, `mongodb`, `search`,
  `images`, `csrf`, `structure` and `urls`. Five categories are new: basics,
  architecture, ai, communication and frontend-tooling.
- **The audit.** `curation.audit` lists every disagreement between the tables
  and the framework pages held: a need, learning path, difficulty entry or
  category keyword naming a page that does not exist, and a page that no
  table mentions. `tests/unit/test_curation_audit.py` fails on any of them,
  and on a catalog entry without its feature list or relations row, a
  learning path that recommends a legacy package, or catalog prose naming a
  major version older than the documentation held.
- **The nightly sync is not held back by it.** A page Laravel adds or removes
  first appears in the nightly documentation pull request. The tests that
  compare tables with `docs/` are marked `corpus` and left out of CI for that
  one branch; the sync report lists the same findings under "Needs
  attention", which opens the degraded-sync issue. Every other pull request
  runs them and fails until the tables are updated.

### Changed in search

- **One ranking across corpora.** A search over several sources is ranked
  from a single index. Each corpus used to be scored against its own word
  statistics, so a word common in the framework docs and rare in a package's
  ("cache", "authentication") put package pages first and left the
  framework's own page off the list. Searches of a single source, and
  `all_versions`, are ranked as before.
- **No source takes the whole page.** When several sources match, one may take
  at most three of five results. "assign roles" returned five Spatie pages.
- **Singular and plural match.** "queue" finds a section that says "queues".
- **Every result can be read.** Service and package pages have no anchors, so
  their results had an empty `anchor` and could not be passed to
  `read_laravel_doc_section`. `section` is always set, and a page with no
  heading of its own is readable too.
- Search results are cached per documentation path, so two servers in one
  process no longer see each other's.

### Added
- [API.md](API.md), generated from the running server and checked by a test;
  [MIGRATING.md](MIGRATING.md); [VERSIONING.md](VERSIONING.md), the
  compatibility policy that takes effect at 1.0.0; and
  [RELEASING.md](RELEASING.md), with the conditions for tagging 1.0.0.
- Documentation for **Laravel Cloud, Nightwatch and Herd**. Each publishes an
  `llms.txt` index, so each is one entry in the service table. Herd's macOS
  and Windows guides are kept under separate paths. Cloud is read from the
  site's single-file export (`llms-full.txt`) in two requests: fetching its
  pages one at a time gets the client blocked by laravel.com, which also hosts
  Forge and Laravel Learn. Cloud's API reference, about 130 pages of OpenAPI
  YAML, is not included.
- **Spatie and Livewire follow the site's current major and page list.** Both
  were hand-kept lists against pinned or unversioned URLs. Laravel Permission
  was two majors behind (v6; the site is on v8) and Livewire had 36 of the 80
  pages Livewire 4 lists. The pinned lists remain as the fallback for a night
  when a site's navigation cannot be read.
- A scheduled GitHub workflow that opens an issue when the newest
  `docs-YYYY-MM-DD` tag is more than four days old. It catches a sync that has
  stopped starting, which no failure email can.
- The project is an installable Python package. `uvx --from
  git+https://github.com/brianirish/laravel-mcp-companion laravel-mcp-companion`
  and `pip install git+...` both work, with the documentation bundled in the
  wheel so no download is needed on first run. Two console scripts are
  installed: `laravel-mcp-companion` and `laravel-mcp-companion-docs`. A
  manual workflow for publishing to PyPI is included; publishing needs a
  one-time PyPI setup first.
- A container `HEALTHCHECK`. Over HTTP it asks the server's `/healthz`; over
  stdio it passes, since there is no port to ask.

### Changed
- **Breaking for anyone running from a clone:** the modules moved into a
  `laravel_mcp_companion/` package. `python laravel_mcp_companion.py` is now
  `python -m laravel_mcp_companion`, and `python docs_updater.py` is
  `python -m laravel_mcp_companion.docs_updater`. Docker users are unaffected.
- `toon-format` comes from PyPI (1.2.0) instead of a pinned git commit of its
  0.9 beta. Three details of the text output change with it: an empty list is
  written `key: []` rather than `key[0]:`, a whole float loses its `.0`
  (`score: 3`), and a string starting with `#` is quoted. Structured content
  is unchanged.
- The server version is written in one place, `pyproject.toml`. The
  `SERVER_VERSION` constant is read from it.
- **Breaking for Docker volumes:** the image runs as an unprivileged user (uid
  10001) instead of root. A named volume mounted at `/app/docs` that an earlier
  image created is owned by root, so `--update-docs` can no longer write to it.
  Remove the volume and let the next run recreate it.
- `:latest` no longer carries unreleased code. The nightly image was built from
  `main` as it stood at the documentation sync, so anything merged since the
  last release shipped to `latest` the same night. It is now the newest
  release's code with that night's documentation. Release candidates and
  patches to an older line no longer move `latest` either.
- The image installs the versions pinned in `uv.lock`. It installed from
  `requirements.txt`, six direct dependencies with open ranges, so two builds of
  one tag could differ in every transitive dependency. CI and the documentation
  pipeline install from the same lockfile. `requirements.txt` and
  `requirements-dev.txt` are removed; `uv sync` replaces them.
- The image is built in two stages, so the compiler toolchain and git are no
  longer in it.

### Internal
- Importing the server no longer contacts GitHub. Version discovery used to run
  at import whenever the versions cache had expired, and rewrote the checked-in
  cache file as a side effect. The import now reads the cache only; the server
  and `docs_updater.py` refresh the list once at startup, and keep the cached
  list if GitHub is unreachable.
- Path containment and the symlink-refusing file open live in one module,
  `path_security.py`, used by both the server and the updater. The server's
  duplicate cache, version parser and metadata reader are gone in favour of the
  ones in `mcp_tools`.
- The coverage gate measures every product module. It left out `doc_search`,
  `metrics`, `tool_schemas` and `path_security`; with them included coverage is
  85%.
- The Docker image no longer contains repository metadata, caches or test
  directories; `.dockerignore` now excludes them.

### Fixed
- `docs_updater --update` exits 0 when the framework docs were already
  current. It treated "nothing changed" as a failure. A framework update that
  does fail no longer stops the services and packages from being updated.
- A `429 Too Many Requests` from a documentation site is retried after the
  pause it asks for, or a growing backoff. It was raised at once, like a 404.
- Spatie, Livewire and Debugbar pages that a site has dropped are removed
  after a complete sync.
- The advertisement at the top of every Livewire docs page is no longer saved.
- `laravel://` resource reads go through the same symlink-refusing open as the
  tools. They used a second file cache that checked a path and then opened it
  in two steps.
- Two servers created in one process no longer share configuration. A module
  global held it, so creating a second server repointed the first one's
  resource handlers.

### Removed
- `toon_encode` no longer falls back to a Python `repr` when encoding fails.
  The failure is raised and reported as an `internal` error.
- **The Laravel Blog and Laravel News sources.** Each was a list of a few
  article titles with links, refetched nightly. They held no documentation,
  and a changed headline was enough to publish a new image. Search and reads
  against `laravel-blog` and `laravel-news` return nothing now.
- The unused JSX-to-markdown converter in the updater.
- Dead server-side code: the unused search and learning-resource formatters,
  the `search_laravel_docs_impl` wrapper that no client could reach, and the
  "requires server context" stubs.

### Security
Three dependencies are upgraded in `uv.lock` for published advisories. None is
a direct dependency of this project; each comes in through FastMCP. As of this
release CI and the Docker image install from the lockfile, so these are the
versions the image ships. A fresh `pip install` resolves its own versions and
gets current releases, which include the fixes. An environment that already
has the older versions keeps them until they are upgraded:
`pip install --upgrade joserfc opentelemetry-api dnspython`.

- `joserfc` 1.7.4 to 1.8.0, for two denial-of-service advisories:
  GHSA-jpxq-7h8p-2q76 (unbounded `recipients` in JWE General JSON) and
  GHSA-9pg5-8c7x-5hfx (compact JWS segments allocated before the size check).
- `opentelemetry-api` 1.45.1 to 1.45.2, for GHSA-mf5v-w3w3-f6cg
  (quadratic-time parsing of the `traceparent` header).
- `dnspython` 2.9.0 to 2.9.2, for GHSA-vvf4-9x63-8xvv (excessive memory and
  CPU use). It is installed for pydantic's email validation.

## [0.14.0] - 2026-11-12

An audit of the nightly documentation sync, and the repairs that came out of
it. Most sources other than the Laravel framework docs had been stale or
failing without any signal, and CI itself had not run since 2026-08-04.

### Added
- The docs and release pipelines email the Harness "Pipeline Alerts" user
  group when a run fails.
- `docs_updater.py --sync-report` prints a per-source health report and exits
  non-zero when a source fetched too little, has not synced recently, or has
  never been saved. The daily sync puts it in the pull request body and fails
  on it, after publishing whatever did sync.

### Changed
- **Forge, Vapor, Nova and Envoyer are read from each site's `llms.txt` index,
  as markdown.** The per-site link discovery and HTML scraping are gone, with
  their hand-kept fallback page lists. Envoyer, whose pages were never
  discovered, now is; Forge gains the knowledge base and API reference pages
  its navigation did not link; Nova follows the newest major in its index.
  Page paths, and so `laravel-external://` URIs, are unchanged for pages that
  still exist. Saved pages now open with a `Source:` line rather than a
  generated `# Service - Section` heading.
- Unified search ranks a core hit as if it scored 5% higher, so the
  framework's own page wins a near-tie against a package or service page. With
  Filament's larger docs, "how do I retry a failed queue job" otherwise led
  with a Filament import-job page (30.04) over "Dealing With Failed Jobs"
  (29.52). A non-core hit with a real lead still ranks first, and reported
  scores are unchanged.
- The nightly sync refetches every source on every run. The fetchers' 24-hour
  cache lined up with the 24-hour schedule, so sources were skipped on
  alternate nights.
- CI no longer runs on tag pushes, which re-tested the commit `main` had just
  tested and spent build credits doing it.
- **Breaking: Filament docs track the current major automatically, and their
  file names change.** They are discovered
  from the site's `llms.txt` index instead of a hand-listed set of pages under
  a pinned `3.x`, which was two majors behind with seven dead pages. Filenames
  now follow the page path (`forms-text-input.md`), so `laravel-package://`
  URIs for the `3.x` files (`panels-*.md`, `forms-fields-*.md`) no longer
  resolve.
- **Breaking: the `laravel-bootcamp` learning source now holds the courses at
  laravel.com/learn, under new file names.** `bootcamp.laravel.com` was folded into that site and no
  longer resolves; the eight saved "bootcamp" pages were all copies of its
  landing page. Courses and lessons are discovered from the site, lessons are
  saved as `<course>-<lesson>.md` with their code samples, and the source key
  is unchanged.

### Fixed
- `docs_updater.py --all-versions` exits 0 when every version is already up to
  date. It exited 1 whenever any version had nothing to update, which the docs
  pipeline read as a failed framework update.
- Stripping image references no longer removes every blank line. Pages fetched
  as markdown (Inertia, Filament) were saved with their paragraphs run together.
- Spatie, Livewire and Debugbar record how many pages they wanted as well as
  how many they fetched, so the sync report can flag a mostly failed fetch.
- The Laracasts topic index is fetched from `laracasts.com/series`;
  `/topics` had become a 404, so the index had never been saved.
- Forge docs follow the move to `laravel.com/forge/docs`. Discovery had
  matched nothing since the move and the fallback list 404'd on 21 of 39
  sections, so 64 of the 82 Forge files in the repository were stale.
- Community package docs were never refreshed by the daily sync: cache age was
  read from file mtime, which a fresh clone resets. Livewire, Filament,
  Inertia, Debugbar and IDE Helper had sat at their 2025-07-30 snapshot.
- The Inertia fetcher saved v1, v2 and v3 pages under the same filenames, with
  v1 winning. Only the newest version in the index is fetched.
- Saved service docs no longer include non-pages (`llms.txt`, `sitemap.xml`,
  the `.md` twin of each page, `#anchor` files) or the sites' feedback widget,
  and a complete sync removes pages that have left a site.
- `--force` now refetches service docs whose cache is still valid.
- The docs pipeline no longer waits on every pull request check. A status
  that never completed hung each run until the stage timed out, so no docs
  tag or Docker image was published from 2026-09-19 to 2026-10-31.
- The docs pipeline opens a pull request only when documentation content
  changed, not for cache timestamps alone, and describes the change in it.
- CI runs again. Two step names Harness rejects had stopped every CI
  execution since 2026-08-04; a test now checks step names against its rule.

## [0.13.0] - 2026-08-03

### Added
- Unified search: `search_laravel_docs` now fans out over every aggregated
  corpus — core versions, service docs, fetched package docs, learning
  resources — with a `sources` filter and a per-hit `source` label.
  `include_external=False` keeps its historical core-only meaning; `version`
  scopes core only, since nothing else is Laravel-versioned.
- `laravel-package://{package}/{path}` resource scheme for fetched package
  documentation, mirroring `laravel-external://`.
- The Inertia fetcher discovers pages from the site's `llms.txt` markdown
  index — the configured JSX source repo was deleted upstream, so every
  daily sync had been silently failing that ecosystem. The Laracasts topic
  extractor now parses the page's SPA payload, which had been yielding zero
  topics.

### Fixed
- Search had never seen most of the corpus it advertised: enumeration was
  single-level, hiding 121 of 147 service files and every Spatie file in
  nested directories, and packages/learning resources were not indexed at
  all. The search→read flow was also broken for service hits since v0.11.0;
  corpus-prefixed files now resolve uniformly with the same containment
  rules.
- 19 of the 22 package-catalog documentation links pointed at paths that
  never existed; all now resolve and are guard-tested. The README's "50+
  curated packages" claim is corrected to the actual 22 and tied to the
  catalog by a test, and the search tool description no longer advertises
  the substring contract removed in v0.11.0.
- Opt-in rate limiting for the HTTP transport's MCP surface (operational
  endpoints stay unlimited — throttling health checks marks healthy
  instances down): `--rate-limit RPS` /
  `RATE_LIMIT_RPS` with a burst knob defaulting to `max(10, 2×RPS)` — the
  limiter counts the MCP handshake against the bucket, so small bursts
  self-throttle. One global token bucket, documented as a throughput cap
  rather than per-client fairness. Off unless configured.
- Report-only latency benchmarks (`pytest -m bench`) against the real
  corpus, printing p50/p95 per operation against the v1.0.0 sub-100ms
  target. First measurements: warm search p95 ~4ms, section reads ~1.4ms.
- Tests pinning graceful-degradation behavior that previously rested on
  luck: search surviving hostile bytes in a corpus file, and throttled
  clients recovering cleanly when the bucket refills.
- Operational endpoints for the HTTP transport: `GET /healthz` (public
  liveness/readiness JSON — `degraded` flags a stale corpus at 200, 503 is
  reserved for no readable documentation) and `GET /metrics` (Prometheus
  text: per-tool call counters, a latency histogram, request counts, uptime,
  documentation age). Metrics require a bearer token whenever auth is
  configured; collection runs through FastMCP middleware with no per-tool
  code changes and no new dependencies.
- End-to-end tests that spawn the real server over stdio and HTTP —
  initialize, search-to-section flows, `.well-known` discovery, Host
  rejection, and bearer auth, all through real transports (`pytest -m e2e`).
  Product coverage rose from 68% to 81% and the CI gate ratcheted to 80.

### Security
- CORS origins reject fnmatch patterns (`*`, `?`, `[`) at startup, the same
  rule `ALLOWED_HOSTS` has enforced since v0.11.0 and for the same reason:
  FastMCP's origin guard pattern-matches its allowlist, so
  `https://*.example.com` admitted any matching `Origin` through the
  DNS-rebinding protection while presenting as a scoped allowlist. Previously
  only a bare `*` was rejected, and only when it was the sole entry.

### Fixed
- The external-services documentation cache never validated after a real
  fetch: no fetch path stamped `cached_at`, so the cache aged from the epoch
  and every request refetched. GitHub-archive fetches additionally wrote no
  `success_rate`, reading back as zero quality — same permanent invalidation.
- An explicit `--port 0` now binds an ephemeral port instead of being
  silently rewritten to 8081.

## [0.12.0] - 2026-07-31

### Added
- The two documentation-update tools run as MCP *tasks* (SEP-1686,
  experimental in spec 2025-11-25): task-aware clients submit and poll instead
  of holding the connection open for up to five minutes. Sync clients keep the
  old behavior — task support is declared "optional". Their blocking bodies
  also moved off the event loop, fixing a live starvation bug where one update
  froze every other connected HTTP client for its full duration.
- `get_laravel_learning_path` called without a path now asks the client which
  of the ten curated paths to fetch, via elicitation with titled options.
  Decline, cancel, and clients without the capability get the old listing.
- The five tabular tools (`search_laravel_docs`, `laravel_docs_info`,
  `list_laravel_docs`, `get_laravel_package_recommendations`,
  `get_laravel_package_info`) return `structuredContent` alongside their TOON
  text and declare real output schemas, replacing FastMCP's auto-wrapped
  `{"result": "<string>"}` shape. The search transform's `call_tool` proxy
  forwards structured content, so both transform modes benefit.
- OAuth 2.1 bearer-token validation for the HTTP transport, as a resource
  server: `--auth-jwks-uri` / `--auth-issuer` / `--auth-audience` /
  `--auth-required-scope` (env: `AUTH_JWKS_URI`, `AUTH_ISSUER`,
  `AUTH_AUDIENCE`, `AUTH_REQUIRED_SCOPES`) against a real authorization
  server, or `AUTH_STATIC_TOKENS` (env only) for development. Issuer and
  audience are mandatory in JWKS mode; misconfiguration fails at startup.
  Without configuration nothing changes.
- MCP Registry metadata: `server.json` (validated against the 2025-12-11
  registry schema), the `io.modelcontextprotocol.server.name` OCI label the
  registry uses to verify image ownership, and a GitHub Actions workflow that
  publishes to the registry on `v*` tags via OIDC. HTTP deployments serve the
  metadata at `/.well-known/mcp/server.json` with the running version stamped
  in.
- The server identifies itself at initialize: version (guarded against
  pyproject drift), website URL, and an embedded SVG icon (SEP-973).

### Changed
- The all-versions `list_laravel_docs` payload is wrapped as
  `{count, versions}` instead of a bare list, because structured content must
  be a JSON object. Single-version output is unchanged.

### Removed
- `package.json`, vestigial npm metadata frozen at 0.8.0 that nothing
  consumed. Registry metadata lives in `server.json`.

## [0.11.0] - 2026-07-31

### Breaking
- `search_laravel_docs` returns ranked documentation *sections* with snippets and
  anchors, rather than files with match counts, and
  `search_laravel_docs_with_context` is removed. Both matched the query as a
  literal substring, so four of seven realistic developer questions returned
  nothing at all; ranking by raw match count also placed `queues.md` 13th of 24
  for "queues", behind a file with a single match. An exact-symbol query such as
  `queue:retry` still works, via a substring fallback.
- `update_laravel_docs` takes `version` rather than `version_param`. Every other
  tool takes `version`, so an assistant following the server's own advice
  guessed it and received a hard error; the name being broken is one that never
  worked.

### Added
- `read_laravel_doc_section` reads one section by anchor or heading, as returned
  by search. Answering "how do I retry a failed queue job" end to end now costs
  about 3,200 tokens against roughly 34,000 for the whole-file path — `queues.md`
  alone is 34,048 tokens, and a quarter of the files exceed 10,000.
- The server now reports the date Laravel last changed the documentation it
  serves. MCP server instructions carry that date for the version being served,
  so an assistant asked about a feature added after it says so rather than
  answering as if the documentation covered it. `laravel_docs_info` reports
  `documentation_date` per version, and `documentation_current_to` /
  `copy_age_days` for the copy as a whole.

  This reads `commit_date` rather than the time of the last fetch. The two
  diverge for a branch Laravel no longer changes: the fetch time recedes
  forever, so five of eight shipped versions were being called stale while
  byte-identical to upstream, with a warning no tool could clear. The staleness
  warning now fires only when *no* version has changed in over 30 days, which
  means the copy itself is behind rather than upstream being quiet, and it
  advises pulling a newer image instead of running a tool that cannot help.
- Tests asserting the project version matches the newest release tag, and stays
  consistent across `pyproject.toml`, `ROADMAP.md`, and `README.md`. The tag
  comparison is the one that matters: during the drift that motivated these
  guards, all three files agreed with each other and only the tags disagreed.
- Tests asserting pytest and coverage are each configured in exactly one place.

### Security
- `laravel_docs_info` never validated its `version` argument. v0.10.0 claimed the
  validator ran "in every tool implementation"; it was called exactly once. The
  value was joined onto the documentation path, giving a read of any
  `<dir>/.metadata/sync_info.json` on the filesystem plus an existence oracle for
  that path — reachable unauthenticated through the default search transform's
  `call_tool` proxy. Being written inline rather than delegating to an `*_impl`
  is how it escaped the sweep.
- The supported-versions cache is now filtered on read. It is the trust root for
  every version allowlist, and the `\d+\.x` shape was enforced only on the GitHub
  API response — so editing one value in `docs/.versions_cache.json`, a file
  shipped in the image and living in a directory users bind-mount, put arbitrary
  strings into the allowlist and disabled every check downstream.
- Enumeration now applies the same containment rule as reading. A symlink inside
  a version directory pointing out of the tree was denied on read but listed by
  `list_laravel_docs` and match-counted by search, and the context search
  returned the surrounding content outright — an oracle over exactly the material
  the read path withholds.
- Closed a TOCTOU between the containment check and the open. Resolving first was
  necessary but not sufficient: a path that is a regular file when checked
  resolves to itself, so replacing it with a symlink before the open still
  leaked, within two attempts under test. `O_NOFOLLOW` makes the refusal part of
  the open. Verified over 88,820 reads against a thread flipping the file between
  a regular file and a symlink to a planted secret: zero leaks.
- `ALLOWED_HOSTS` rejects wildcards. FastMCP matches allowed hosts with `fnmatch`,
  so a pattern entry matched every `Host` header and silently disabled
  DNS-rebinding protection while still presenting as a configured allowlist.
  Wildcard CORS origins were already rejected; hosts now are too, on both the flag
  and the environment path.

### Changed
- Documentation syncs are tagged `docs-YYYY-MM-DD` instead of incrementing the
  patch version, and no longer publish a GitHub Release. Version numbers now
  describe the software rather than counting days of content refreshes.
- Coverage is measured against the product modules only, with branch coverage
  enabled in one place, so a bare `pytest` and CI report the same figure. The
  previous CI invocation also measured the test suite, inflating the reported
  number well above actual product coverage.
- CI installs Python 3.12 rather than inheriting the runner image's 3.10. The
  project declares `requires-python = ">=3.12"`, so the only pipeline that runs
  had never validated a supported interpreter. The daily documentation job now
  does the same, and installs from `requirements.txt` instead of a hand-listed
  set that had drifted from it.

### Fixed
- Removed a Harness cache configuration that failed on every run — it supplied
  no cache key, which the plugin requires for custom paths — leaving the test
  stage permanently degraded and masking the status of the steps that matter.
- The release pipeline fires on version tags again. Its trigger carried two
  payload conditions, `v*` and `docs-*`, and Harness ANDs them, so no tag could
  ever satisfy both and nothing released. Both triggers are now mirrored into
  `.harness/` so the configuration is reviewable rather than living only in
  clickops.

## [0.10.0] - 2026-07-30

### Breaking
- `tools/list` now returns a search-first surface (`search_tools`, `call_tool`,
  plus a pinned `search_laravel_docs`) rather than all 26 tools. Use
  `--transform-mode none` to restore the previous listing.
- The HTTP transport binds `127.0.0.1` instead of `0.0.0.0`, validates `Host`
  and `Origin` headers, and sends no CORS headers unless `--cors-origin` is
  given. Docker is unaffected. Non-loopback binds now require `--allowed-host`.
- Documentation search covers the configured Laravel version rather than all
  supported versions; pass `all_versions: true` for the previous behavior.
- Unsupported `version` arguments are rejected with an explicit error instead of
  falling through to a filesystem lookup.

### Security
- Fixed arbitrary `.md` file read via an unvalidated `version` argument, which
  was joined onto the documentation path while the containment check derived its
  base from that same untrusted value.
- Replaced two independently broken path containment checks — one using
  `Path.absolute()`, which does not resolve `..`, and one using a string prefix
  comparison that treated `12.x-backup` as inside `12.x`.
- Fixed unauthenticated network exposure: wildcard CORS origins combined with
  credentials caused arbitrary origins to be reflected back as trusted.
- Fixed arbitrary `.md` overwrite from a hostile upstream, where section names
  scraped from remote HTML were used directly as file paths.
- Validated learning-resource `source` parameters and updater versions that
  previously allowed directory enumeration and out-of-tree directory creation.

### Added
- `--transform-mode {search,code,none}` selecting the tool exposure strategy,
  including experimental Code Mode with sandboxed Python execution.
- `--cors-origin` and `--allowed-host` for explicit HTTP allowlists.

### Fixed
- Documentation is no longer served stale after an update; the update tools
  cleared only one of two caches.
- Package recommendations now account for name and description matches, which a
  scoring expression had been discarding.

### Changed
- FastMCP floor raised to 3.4.5 and Starlette to 1.3.1.
- Startup reads the supported-version list from cache with a 24-hour TTL, and
  all network calls have timeouts.

[Unreleased]: https://github.com/brianirish/laravel-mcp-companion/compare/v1.1.1...HEAD
[1.1.1]: https://github.com/brianirish/laravel-mcp-companion/compare/v1.1.0...v1.1.1
[1.1.0]: https://github.com/brianirish/laravel-mcp-companion/compare/v1.0.1...v1.1.0
[1.0.1]: https://github.com/brianirish/laravel-mcp-companion/compare/v1.0.0...v1.0.1
[1.0.0]: https://github.com/brianirish/laravel-mcp-companion/compare/v1.0.0-rc1...v1.0.0
[1.0.0-rc1]: https://github.com/brianirish/laravel-mcp-companion/compare/v0.15.1...v1.0.0-rc1
[0.15.1]: https://github.com/brianirish/laravel-mcp-companion/compare/v0.15.0...v0.15.1
[0.15.0]: https://github.com/brianirish/laravel-mcp-companion/compare/v0.14.0...v0.15.0
[0.14.0]: https://github.com/brianirish/laravel-mcp-companion/compare/v0.13.0...v0.14.0
[0.13.0]: https://github.com/brianirish/laravel-mcp-companion/compare/v0.12.0...v0.13.0
[0.12.0]: https://github.com/brianirish/laravel-mcp-companion/compare/v0.11.0...v0.12.0
[0.11.0]: https://github.com/brianirish/laravel-mcp-companion/compare/v0.10.0...v0.11.0
[0.10.0]: https://github.com/brianirish/laravel-mcp-companion/compare/v0.9.145...v0.10.0
