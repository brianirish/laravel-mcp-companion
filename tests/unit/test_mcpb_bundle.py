"""The Claude Desktop bundle that scripts/build_mcpb.py writes.

The bundle is a manifest, a pyproject.toml with one dependency and a three-line
entry point. Nothing in it is written by hand for a release: it all comes
from pyproject.toml, and these tests hold it to that.
"""

import importlib.util
import json
import struct
import tomllib
import zipfile
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def builder():
    spec = importlib.util.spec_from_file_location("build_mcpb", REPO_ROOT / "scripts" / "build_mcpb.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def project():
    return tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]


@pytest.fixture
def bundle(builder, tmp_path):
    return zipfile.ZipFile(builder.write_bundle(tmp_path))


class TestTheManifest:
    def test_has_every_field_the_specification_requires(self, builder, project):
        manifest = builder.build_manifest(project)

        assert {"manifest_version", "name", "version", "description", "author", "server"} <= set(manifest)
        assert manifest["author"]["name"]

    def test_carries_the_project_version_and_no_other(self, builder, project):
        assert builder.build_manifest(project)["version"] == project["version"]

    def test_is_started_by_uv_from_inside_the_bundle(self, builder, project):
        server = builder.build_manifest(project)["server"]

        assert server["type"] == "uv"
        assert server["mcp_config"]["command"] == "uv"
        assert server["mcp_config"]["args"] == ["run", "--directory", "${__dirname}", server["entry_point"]]

    def test_uv_server_type_needs_manifest_version_0_4(self, builder, project):
        assert builder.build_manifest(project)["manifest_version"] == "0.4"

    def test_asks_for_one_python_and_not_for_that_or_newer(self, builder, project):
        """Given a range, uv downloads the newest Python, where a dependency
        may have no built wheel yet and is compiled from source."""
        assert project["requires-python"] == ">=3.12"
        assert builder.bundle_python(project) == "3.12"
        assert builder.build_manifest(project)["compatibility"]["runtimes"]["python"] == ">=3.12,<3.13"

    def test_a_requirement_it_cannot_read_stops_the_build(self, builder):
        with pytest.raises(ValueError):
            builder.bundle_python({"requires-python": "~=3.12"})

    def test_names_an_icon_that_is_in_the_bundle(self, builder, project, tmp_path):
        manifest = builder.build_manifest(project)

        assert manifest["icon"] in zipfile.ZipFile(builder.write_bundle(tmp_path)).namelist()

    def test_names_only_tools_the_server_has(self, builder, project):
        contract = json.loads((REPO_ROOT / "tests" / "protocol" / "contract.json").read_text(encoding="utf-8"))
        served = json.dumps(contract)

        for tool in builder.build_manifest(project)["tools"]:
            assert f'"{tool["name"]}"' in served, f"the manifest lists {tool['name']}, which the contract does not"

    def test_gives_no_email_address(self, builder, project):
        assert "email" not in builder.build_manifest(project)["author"]


class TestTheBundle:
    def test_holds_four_files_and_nothing_else(self, bundle):
        assert sorted(bundle.namelist()) == ["icon.png", "manifest.json", "pyproject.toml", "src/server.py"]

    def test_the_icon_is_a_square_png_of_512_pixels(self, bundle):
        data = bundle.read("icon.png")
        width, height = struct.unpack(">II", data[16:24])

        assert data[:8] == b"\x89PNG\r\n\x1a\n"
        assert (width, height) == (512, 512)
        assert len(data) < 100_000

    def test_is_named_for_the_version(self, builder, project, tmp_path):
        assert builder.write_bundle(tmp_path).name == f"laravel-mcp-companion-{project['version']}.mcpb"

    def test_depends_on_exactly_this_version_from_pypi(self, bundle, project):
        inner = tomllib.loads(bundle.read("pyproject.toml").decode())["project"]

        assert inner["dependencies"] == [f"laravel-mcp-companion=={project['version']}"]
        assert inner["requires-python"] == "==3.12.*"
        assert inner["name"] != project["name"], "the bundle must not shadow the package it installs"

    def test_the_entry_point_calls_the_entry_point_the_package_has(self, bundle, project):
        from laravel_mcp_companion import server

        manifest = json.loads(bundle.read("manifest.json"))
        source = bundle.read(manifest["server"]["entry_point"]).decode()

        compile(source, "server.py", "exec")
        assert "from laravel_mcp_companion.server import main" in source
        assert callable(server.main)
        assert project["scripts"]["laravel-mcp-companion"] == "laravel_mcp_companion.server:main"

    def test_the_same_version_gives_the_same_bytes(self, builder, tmp_path):
        first = builder.write_bundle(tmp_path / "a").read_bytes()
        second = builder.write_bundle(tmp_path / "b").read_bytes()

        assert first == second

    def test_carries_no_dependencies_of_its_own(self, bundle):
        """A "uv" bundle must not hold server/lib or a virtual environment."""
        assert not [name for name in bundle.namelist() if name.startswith(("server/", ".venv/"))]
