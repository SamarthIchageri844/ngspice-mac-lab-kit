import subprocess
import tempfile
import os
from pathlib import Path
from typing import Dict, Any, Optional

class NgspiceRunner:
    """Executes ngspice netlists in batch mode with robust timeout and artifact handling."""

    def __init__(self, ngspice_path: str = "ngspice", timeout_sec: float = 30.0):
        self.ngspice_path = ngspice_path
        self.timeout_sec = timeout_sec

    def run_netlist(self, netlist_content: str, circuit_name: str = "circuit") -> Dict[str, Any]:
        """
        Runs an ngspice netlist string in batch mode.
        Returns a dict with success, stdout, stderr, returncode, and temp directory files.
        """
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            cir_file = tmp_path / f"{circuit_name}.cir"
            cir_file.write_text(netlist_content, encoding="utf-8")

            # Run ngspice in batch mode (-b)
            cmd = [self.ngspice_path, "-b", cir_file.name]

            try:
                result = subprocess.run(
                    cmd,
                    cwd=tmpdir,
                    capture_output=True,
                    text=True,
                    timeout=self.timeout_sec,
                    env={**os.environ, "GIT_PAGER": "cat", "PAGER": "cat"}
                )

                # Gather all generated data files (e.g., .txt, .dat, .csv)
                artifacts = {}
                for f in tmp_path.iterdir():
                    if f.name != f"{circuit_name}.cir" and f.is_file():
                        try:
                            artifacts[f.name] = f.read_text(encoding="utf-8", errors="ignore")
                        except Exception:
                            pass

                success = (result.returncode == 0) and ("error" not in result.stderr.lower() or "warning" in result.stderr.lower())
                # Some ngspice runs succeed with returncode 0 even if minor warnings occur

                return {
                    "success": result.returncode == 0,
                    "returncode": result.returncode,
                    "stdout": result.stdout,
                    "stderr": result.stderr,
                    "artifacts": artifacts,
                    "tmpdir": tmpdir
                }
            except subprocess.TimeoutExpired:
                return {
                    "success": False,
                    "returncode": -1,
                    "stdout": "",
                    "stderr": f"Ngspice execution timed out after {self.timeout_sec} seconds.",
                    "artifacts": {},
                    "tmpdir": tmpdir
                }
            except Exception as e:
                return {
                    "success": False,
                    "returncode": -1,
                    "stdout": "",
                    "stderr": str(e),
                    "artifacts": {},
                    "tmpdir": tmpdir
                }
