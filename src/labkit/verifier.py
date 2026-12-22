import json
from pathlib import Path
from typing import Dict, Any, List, Tuple
import numpy as np

class SpecVerifier:
    """Verifies circuit simulation results against specification thresholds."""

    @staticmethod
    def verify_spec(spec_data: Dict[str, Any], sim_results: Dict[str, Any], stdout: str = "") -> Dict[str, Any]:
        """
        Evaluates spec metrics against simulation data.
        Returns a detailed report with status (PASS/FAIL), measured values, and margins.
        """
        checks = spec_data.get("checks", [])
        results = []
        overall_pass = True

        for check in checks:
            metric = check.get("metric")
            target = check.get("target")
            tolerance = check.get("tolerance", 0.1) # default 10%
            op = check.get("operator", "approx") # approx, min, max, range

            measured = None
            passed = False
            msg = ""

            if metric == "dc_voltage":
                node = check.get("node")
                # Search in sim results or stdout op point
                measured = sim_results.get(node)
                if measured is None and stdout:
                    # Parse from stdout
                    for line in stdout.splitlines():
                        if f"v({node})" in line.lower() or f"{node}" in line.lower():
                            tokens = line.split()
                            for idx, t in enumerate(tokens):
                                if t == "=" and idx + 1 < len(tokens):
                                    try:
                                        measured = float(tokens[idx+1])
                                    except ValueError:
                                        pass
                if measured is not None:
                    if op == "approx":
                        diff = abs(measured - target)
                        allowed = abs(target * tolerance) if target != 0 else tolerance
                        passed = diff <= allowed
                        msg = f"Measured {measured:.4f} vs Target {target} (diff: {diff:.4f})"
                    elif op == "min":
                        passed = measured >= target
                        msg = f"Measured {measured:.4f} >= Target {target}"
                    elif op == "max":
                        passed = measured <= target
                        msg = f"Measured {measured:.4f} <= Target {target}"
            elif metric == "cutoff_frequency" or metric == "bandwidth_3db":
                freqs = sim_results.get("freq")
                mag = sim_results.get("magnitude")
                if freqs is not None and mag is not None:
                    max_mag = np.max(mag)
                    target_mag = max_mag / np.sqrt(2) # -3dB point
                    # Find frequency where magnitude crosses target_mag
                    idx = np.argmin(np.abs(mag - target_mag))
                    measured = float(freqs[idx])
                    diff = abs(measured - target)
                    allowed = target * tolerance
                    passed = diff <= allowed
                    msg = f"Measured -3dB Freq {measured:.2f} Hz vs Target {target} Hz"
            elif metric == "dc_gain":
                mag = sim_results.get("magnitude")
                if mag is not None:
                    measured = float(mag[0]) # low frequency gain
                    diff = abs(measured - target)
                    passed = diff <= abs(target * tolerance)
                    msg = f"Measured DC Gain {measured:.2f} vs Target {target}"
            elif metric == "clipping_level":
                voltages = sim_results.get("output_voltage")
                if voltages is not None:
                    measured = float(np.max(np.abs(voltages)))
                    passed = abs(measured - target) <= abs(target * tolerance)
                    msg = f"Measured Peak {measured:.4f} vs Target {target}"

            if measured is None:
                passed = False
                msg = f"Metric '{metric}' could not be computed from simulation results."

            if not passed:
                overall_pass = False

            results.append({
                "metric": metric,
                "target": target,
                "measured": measured,
                "passed": passed,
                "message": msg
            })

        return {
            "circuit": spec_data.get("circuit_name", "unknown"),
            "passed": overall_pass,
            "checks": results
        }
