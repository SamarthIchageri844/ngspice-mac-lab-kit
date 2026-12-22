import json
from pathlib import Path
from typing import Dict, Any, List, Tuple
import numpy as np

class SpecVerifier:
    """Verifies circuit simulation results against specification thresholds."""

    @staticmethod
    def verify_spec(spec_data: Dict[str, Any], sim_results: Dict[str, Any], stdout: str = "") -> Dict[str, Any]:
        checks = spec_data.get("checks", [])
        results = []
        overall_pass = True

        for check in checks:
            metric = check.get("metric")
            target = check.get("target")
            tolerance = check.get("tolerance", 0.1)
            op = check.get("operator", "approx")

            measured = None
            passed = False
            msg = ""

            if metric == "dc_voltage":
                node = check.get("node")
                measured = sim_results.get(node)
                if measured is None:
                    for k, v in sim_results.items():
                        if k.lower() == node.lower() or f"v({k})".lower() == node.lower():
                            measured = v
                            break
                if measured is None and stdout:
                    for line in stdout.splitlines():
                        if node.lower() in line.lower():
                            tokens = line.split()
                            for idx, t in enumerate(tokens):
                                if t == "=" and idx + 1 < len(tokens):
                                    try:
                                        measured = float(tokens[idx+1])
                                    except ValueError:
                                        pass
                if measured is not None:
                    if hasattr(measured, "__len__") and not isinstance(measured, (str, bytes)):
                        measured_val = float(measured[-1])
                    elif hasattr(measured, "item"):
                        try:
                            measured_val = float(measured.item())
                        except ValueError:
                            measured_val = float(measured[0])
                    else:
                        measured_val = float(measured)

                    if op == "approx":
                        diff = abs(measured_val - target)
                        allowed = abs(target * tolerance) if target != 0 else tolerance
                        passed = diff <= allowed
                        msg = f"Measured {measured_val:.4f} vs Target {target} (diff: {diff:.4f})"
                    elif op == "min":
                        passed = measured_val >= target
                        msg = f"Measured {measured_val:.4f} >= Target {target}"
                    elif op == "max":
                        passed = measured_val <= target
                        msg = f"Measured {measured_val:.4f} <= Target {target}"
            elif metric == "cutoff_frequency" or metric == "bandwidth_3db":
                freqs = sim_results.get("freq")
                mag = sim_results.get("magnitude")
                if freqs is not None and mag is not None:
                    max_mag = mag[0] # Low frequency passband magnitude
                    target_mag = max_mag - 3.0 # -3dB in dB scale
                    idx = np.argmin(np.abs(mag - target_mag))
                    measured = float(freqs[idx])
                    diff = abs(measured - target)
                    allowed = target * tolerance
                    passed = diff <= allowed
                    msg = f"Measured -3dB Freq {measured:.2f} Hz vs Target {target} Hz"
            elif metric == "dc_gain":
                mag = sim_results.get("magnitude")
                if mag is not None:
                    measured = float(mag[0])
                    diff = abs(measured - target)
                    passed = diff <= abs(target * tolerance) if target != 0 else diff <= tolerance
                    msg = f"Measured DC Gain {measured:.2f} vs Target {target}"
            elif metric == "clipping_level":
                voltages = sim_results.get("voltage")
                if voltages is not None:
                    measured = float(np.max(voltages))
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
                "measured": float(measured_val) if 'measured_val' in locals() and measured_val is not None else (float(measured) if measured is not None else None),
                "passed": passed,
                "message": msg
            })

        return {
            "circuit": spec_data.get("circuit_name", "unknown"),
            "passed": overall_pass,
            "checks": results
        }
