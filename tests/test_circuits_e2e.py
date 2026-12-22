import subprocess

import pytest

from labkit.cli import CIRCUITS, run_circuit_cmd


def check_ngspice_available():
    try:
        subprocess.run(["ngspice", "-v"], capture_output=True, check=True)
        return True
    except (OSError, subprocess.SubprocessError):
        return False

@pytest.mark.skipif(not check_ngspice_available(), reason="ngspice not installed in environment")
@pytest.mark.parametrize("circuit_name", CIRCUITS)
def test_circuit_e2e(circuit_name):
    passed = run_circuit_cmd(circuit_name)
    assert passed, f"Circuit {circuit_name} failed spec verification."
