"""Resource URIs are held to the length limit tool arguments are.

The tool wrapper refuses a string argument over 1,000 characters. The three
resource schemes did not go through it, and resolving a path takes time
quadratic in its length: over HTTP one long `laravel://` URI held a worker
thread for seconds, and a few dozen at once held every thread, so searches
waited behind them.
"""

from unittest.mock import patch

import pytest

from laravel_mcp_companion.tools.registry import MAX_ARGUMENT_LENGTH

LONG = "a/" * MAX_ARGUMENT_LENGTH + "x"


@pytest.fixture
def server(temp_dir):
    from laravel_mcp_companion.server import create_mcp_server

    (temp_dir / "12.x").mkdir()
    (temp_dir / "12.x" / "routing.md").write_text("# Routing\n\nRoutes.\n")
    (temp_dir / "packages" / "livewire").mkdir(parents=True)
    (temp_dir / "external" / "forge").mkdir(parents=True)
    return create_mcp_server("TestServer", temp_dir, "12.x", transform_mode=None)


async def read(server, uri):
    from fastmcp import Client

    async with Client(server) as client:
        return (await client.read_resource(uri))[0].text


@pytest.mark.parametrize("uri", [
    f"laravel://{LONG}",
    f"laravel-external://forge/{LONG}",
    f"laravel-package://livewire/{LONG}",
    f"laravel-package://{'p' * (MAX_ARGUMENT_LENGTH + 1)}/intro.md",
], ids=["laravel path", "service path", "package path", "package name"])
async def test_an_overlong_uri_is_refused_before_any_path_is_resolved(server, uri):
    with patch("laravel_mcp_companion.server.resolve_contained_path", side_effect=AssertionError("resolved")):
        text = await read(server, uri)

    assert text.startswith("Refused:")
    assert f"the limit is {MAX_ARGUMENT_LENGTH}" in text


async def test_a_long_path_within_the_limit_is_still_looked_up(server):
    # Half the limit, in short components: a name over 255 characters, or a
    # whole path over macOS's 1,024, fails in the operating system before the
    # lookup can say "not found".
    within = ("d" * 99 + "/") * 5 + "page.md"

    text = await read(server, f"laravel://{within}")

    assert not text.startswith("Refused:")
    assert "not found" in text


async def test_an_ordinary_read_is_unchanged(server):
    assert "Routes." in await read(server, "laravel://routing.md")
