#!/usr/bin/env python3
"""Build the bundle that installs this server in Claude Desktop.

    python scripts/build_mcpb.py            # writes dist/laravel-mcp-companion-X.Y.Z.mcpb
    python scripts/build_mcpb.py --out DIR

A .mcpb file is a zip archive with a manifest.json that tells the client how
to start the server (https://github.com/modelcontextprotocol/mcpb). Opening
one in Claude Desktop installs it, with no Python, Docker or configuration
file for the user to set up.

The bundle holds no code of its own and no documentation. It is four small
files:

    manifest.json    what the server is and how to start it
    pyproject.toml   one dependency: this version of the package on PyPI
    src/server.py    calls the package's own entry point
    icon.png         what the client shows beside the name: assets/icon.png,
                     which is the server's own icon.svg drawn as a PNG

The manifest's server type is "uv": the client runs `uv run`, which installs
the package from PyPI the first time, with the documentation that version
carries, and starts it. So the bundle for a version works only once that
version is on PyPI, and the first start needs the network.

The bundle asks for one Python, the oldest the package allows, and not for
"that or newer". Claude Desktop starts uv with a bare PATH, so uv finds no
Python it can use and downloads one; given a range it downloads the newest.
On a Python released a few months ago some dependency has no built wheel
yet, and uv compiles it from source: with 3.15, pydantic-monty was built from
Rust and the install sat at "Installing..." for minutes. The oldest allowed
is the Python that CI and the Docker image run.

Everything else in the bundle is derived from pyproject.toml, so a release
has no further place to write the version. The archive is built the same way every
time: the same version gives the same bytes.
"""

import argparse
import json
import re
import sys
import tomllib
import zipfile
from pathlib import Path
from typing import Any, Dict, Union

REPO_ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = "https://github.com/brianirish/laravel-mcp-companion"

# The version of the manifest specification this is written to. "uv" as a
# server type came in 0.4.
MANIFEST_VERSION = "0.4"

ENTRY_POINT = "src/server.py"
ICON = "icon.png"
ICON_SOURCE = REPO_ROOT / "assets" / "icon.png"
ENTRY_SOURCE = '''"""Starts Laravel MCP Companion. The package is installed by uv from pyproject.toml."""

from laravel_mcp_companion.server import main

if __name__ == "__main__":
    main()
'''

LONG_DESCRIPTION = """\
Laravel's documentation, held on your machine: the framework docs for every \
version from 6.x to 13.x, the first-party services (Forge, Vapor, Envoyer, \
Nova, Cloud, Nightwatch, Herd) and widely used packages.

Claude searches it by section and reads only the section it needs. Nothing \
is sent to a documentation service while it runs. The first start installs \
the server from PyPI and needs the network; after that it works offline."""

# The two tools a client is shown by default. The others are reached through
# the two the FastMCP framework adds for finding and calling tools, which is
# why tools_generated is true.
LISTED_TOOLS = [
    {"name": "search_laravel_docs", "description": "Search the documentation by section, across every source"},
    {"name": "read_laravel_doc_section", "description": "Read one section of a documentation page"},
]


def project_metadata(repo_root: Path = REPO_ROOT) -> Dict[str, Any]:
    with open(repo_root / "pyproject.toml", "rb") as f:
        project: Dict[str, Any] = tomllib.load(f)["project"]
    return project


def bundle_python(project: Dict[str, Any]) -> str:
    """The one Python the bundle runs on: the oldest the package allows.
    ">=3.12" gives "3.12"."""
    match = re.fullmatch(r">=\s*(\d+)\.(\d+)", project["requires-python"].strip())
    if not match:
        raise ValueError(f"cannot read a lowest Python from requires-python {project['requires-python']!r}")
    return f"{match.group(1)}.{match.group(2)}"


def build_manifest(project: Dict[str, Any]) -> Dict[str, Any]:
    major, minor = bundle_python(project).split(".")
    return {
        "manifest_version": MANIFEST_VERSION,
        "name": project["name"],
        "display_name": "Laravel MCP Companion",
        "version": project["version"],
        "description": project["description"],
        "long_description": LONG_DESCRIPTION,
        "author": {"name": project["authors"][0]["name"], "url": "https://github.com/brianirish"},
        "icon": ICON,
        "repository": {"type": "git", "url": REPOSITORY},
        "homepage": REPOSITORY,
        "documentation": f"{REPOSITORY}#readme",
        "support": f"{REPOSITORY}/issues",
        "server": {
            "type": "uv",
            "entry_point": ENTRY_POINT,
            "mcp_config": {
                "command": "uv",
                "args": ["run", "--directory", "${__dirname}", ENTRY_POINT],
            },
        },
        "tools": LISTED_TOOLS,
        "tools_generated": True,
        "keywords": project["keywords"],
        "license": "MIT",
        "compatibility": {
            "platforms": ["darwin", "linux", "win32"],
            "runtimes": {"python": f">={major}.{minor},<{major}.{int(minor) + 1}"},
        },
    }


def bundle_pyproject(project: Dict[str, Any]) -> str:
    """The bundle's own pyproject.toml: it depends on exactly this version of
    the package and is not a package itself."""
    return (
        "[project]\n"
        f'name = "{project["name"]}-bundle"\n'
        f'version = "{project["version"]}"\n'
        'description = "Installs Laravel MCP Companion from PyPI for a Claude Desktop bundle"\n'
        f'requires-python = "=={bundle_python(project)}.*"\n'
        f'dependencies = ["{project["name"]}=={project["version"]}"]\n'
    )


def bundle_files(project: Dict[str, Any]) -> Dict[str, Union[str, bytes]]:
    return {
        "manifest.json": json.dumps(build_manifest(project), indent=2) + "\n",
        "pyproject.toml": bundle_pyproject(project),
        ENTRY_POINT: ENTRY_SOURCE,
        ICON: ICON_SOURCE.read_bytes(),
    }


def write_bundle(out_dir: Path, repo_root: Path = REPO_ROOT) -> Path:
    project = project_metadata(repo_root)
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f'{project["name"]}-{project["version"]}.mcpb'
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, content in sorted(bundle_files(project).items()):
            # A fixed date and mode, so the same version gives the same bytes.
            entry = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            entry.compress_type = zipfile.ZIP_DEFLATED
            entry.external_attr = 0o644 << 16
            archive.writestr(entry, content)
    return path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=REPO_ROOT / "dist", help="Directory to write the bundle to (default: dist)")
    args = parser.parse_args()
    print(write_bundle(args.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
