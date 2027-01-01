"""Every module compiles without a warning.

Python reports an invalid escape sequence as a SyntaxWarning when it compiles
a module, so one in a docstring is printed to standard error the first time
the server is started, and on every start where the compiled file cannot be
kept. 1.1.0 shipped one.
"""

import warnings
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
MODULES = sorted(
    path
    for folder in ("laravel_mcp_companion", "scripts")
    for path in (ROOT / folder).rglob("*.py")
)


def test_there_are_modules_to_check():
    assert len(MODULES) > 10


@pytest.mark.parametrize("path", MODULES, ids=lambda p: str(p.relative_to(ROOT)))
def test_module_compiles_without_a_warning(path):
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        compile(path.read_text(encoding="utf-8"), str(path), "exec")
