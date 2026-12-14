import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]


def test_python_m_briefing_help():
    r = subprocess.run([sys.executable, "-m", "briefing", "--help"], capture_output=True, text=True)
    assert r.returncode == 0 and "collect" in r.stdout


@pytest.mark.skipif(not (ROOT / ".venv/bin/python").exists(), reason="no .venv (CI)")
def test_launcher_from_other_folder_ignores_active_venv(tmp_path):
    env = {**os.environ, "VIRTUAL_ENV": "/some/other/venv"}
    r = subprocess.run([ROOT / "briefing", "--help"], cwd=tmp_path, env=env, capture_output=True, text=True)
    assert r.returncode == 0 and "collect" in r.stdout
