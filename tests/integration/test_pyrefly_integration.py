"""pyrefly, the checker the family is moving to, against the same two environments.

It types a pytest fixture from the fixture's own return value where basedpyright leaves an
unannotated parameter Unknown, so a stub that was merely loose under one is an error under the
other. `MockContext.run` was that case: declared as a method, every
`c.run.assert_called_once_with(...)` in a consumer's tests was reported.
"""

import subprocess
from pathlib import Path

import pytest

from tests.integration.conftest import probe_sources
from tests.integration.test_consumer_integration import USAGE_PROBE, import_everything


def run_pyrefly(venv_basedpyright: Path, tmp_path: Path) -> subprocess.CompletedProcess[str]:
    """The `default` preset: `strict` would report the probe's own deliberate `Any`, which says
    nothing about the stubs. A config file is written because without one pyrefly runs a preset that
    reports almost nothing."""
    probe_sources(tmp_path, {"all_names.py": import_everything(), "usage.py": USAGE_PROBE})
    (tmp_path / "pyrefly.toml").write_text('preset = "default"\nmin-severity = "warn"\n', encoding="utf-8")
    pyrefly = venv_basedpyright.parent / "pyrefly"
    python = venv_basedpyright.parent / "python"
    return subprocess.run(
        [str(pyrefly), "check", "--python-interpreter-path", str(python)],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )


@pytest.mark.smoke
def test_pyrefly_resolves_every_name_without_invoke_installed(venv_without_invoke: Path, tmp_path: Path):
    proc = run_pyrefly(venv_without_invoke, tmp_path)
    assert proc.returncode == 0, f"pyrefly, invoke absent:\n{proc.stdout}{proc.stderr}"


@pytest.mark.smoke
def test_pyrefly_is_not_regressed_by_the_stubs_where_invoke_is_installed(venv_with_invoke: Path, tmp_path: Path):
    proc = run_pyrefly(venv_with_invoke, tmp_path)
    assert proc.returncode == 0, f"pyrefly, invoke installed:\n{proc.stdout}{proc.stderr}"
