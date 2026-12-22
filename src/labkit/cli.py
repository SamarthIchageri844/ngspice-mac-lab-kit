import argparse
import json
import sys
from pathlib import Path

import matplotlib
import numpy as np

from labkit.parser import NgspiceParser
from labkit.plotter import CircuitPlotter
from labkit.runner import NgspiceRunner
from labkit.verifier import SpecVerifier

CIRCUITS = [
    "rc_lowpass",
    "voltage_divider_load",
    "diode_clipper",
    "bjt_ce_amp",
    "opamp_inverting",
    "rlc_bandpass",
    "wien_oscillator"
]

def get_circuits_dir() -> Path:
    p = Path("circuits")
    if not p.exists():
        p = Path(__file__).resolve().parent.parent.parent / "circuits"
    return p

def run_circuit_cmd(circuit_name: str) -> bool:
    c_dir = get_circuits_dir() / circuit_name
    cir_file = c_dir / "circuit.cir"
    spec_file = c_dir / "spec.json"

    if not cir_file.exists() or not spec_file.exists():
        print(f"Error: Circuit '{circuit_name}' files not found at {c_dir}")
        return False

    print(f"=== Running Circuit: {circuit_name} ===")
    netlist = cir_file.read_text(encoding="utf-8")
    spec = json.loads(spec_file.read_text(encoding="utf-8"))

    runner = NgspiceRunner()
    res = runner.run_netlist(netlist, circuit_name=circuit_name)

    if not res["success"]:
        print(f"Simulation failed for {circuit_name}:\n{res['stderr']}")
        return False

    print("Simulation completed successfully.")

    artifacts = res["artifacts"]
    sim_results = {}

    for fname, content in artifacts.items():
        parsed = NgspiceParser.parse_wrdata(content)
        if "freq" in fname or "ac" in fname:
            if "sweep" in parsed:
                sim_results["freq"] = parsed["sweep"]
            if "vec_1" in parsed:
                sim_results["magnitude"] = 20 * np.log10(np.maximum(np.abs(parsed["vec_1"]), 1e-15))
            elif "vec_2" in parsed:
                sim_results["magnitude"] = 20 * np.log10(np.maximum(np.abs(parsed["vec_2"]), 1e-15))
        elif "tran" in fname or "tr" in fname or "clipper" in fname:
            if "sweep" in parsed:
                sim_results["time"] = parsed["sweep"]
            if "vec_1" in parsed:
                sim_results["voltage"] = parsed["vec_1"]
        elif "op" in fname or "vdiv" in fname:
            if "sweep" in parsed:
                sim_results["sweep"] = parsed["sweep"]
            if "vec_1" in parsed:
                sim_results["v(out)"] = float(parsed["vec_1"][-1])

    report = SpecVerifier.verify_spec(spec, sim_results, res["stdout"])
    print(json.dumps(report, indent=2))

    out_dir = Path("build") / circuit_name
    out_dir.mkdir(parents=True, exist_ok=True)

    for fname, content in artifacts.items():
        parsed = NgspiceParser.parse_wrdata(content)
        if "sweep" in parsed and len(parsed) > 1:
            if "freq" in fname or "ac" in fname:
                freqs = parsed["sweep"]
                tf = parsed.get("vec_2", parsed.get("vec_1"))
                if tf is not None:
                    CircuitPlotter.plot_bode(freqs, tf, circuit_name, out_dir / "bode.png")
            elif "tran" in fname or "clipper" in fname:
                t = parsed["sweep"]
                sigs = {f"v{i}": v for i, (k, v) in enumerate(parsed.items()) if k != "sweep"}
                CircuitPlotter.plot_transient(t, sigs, circuit_name, out_dir / "transient.png")

    return report["passed"]

def main():
    parser = argparse.ArgumentParser(description="ngspice-mac-lab-kit CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("list", help="List all available benchmark circuits")

    run_parser = subparsers.add_parser("run", help="Run a specific circuit simulation")
    run_parser.add_argument("circuit", choices=CIRCUITS)

    subparsers.add_parser("run-all", help="Run all benchmark circuits and verify specs")

    dash_parser = subparsers.add_parser("dashboard", help="Launch interactive web dashboard")
    dash_parser.add_argument("--port", type=int, default=8000, help="Port for dashboard")

    subparsers.add_parser("doctor", help="Check system dependencies (ngspice, python, numpy, matplotlib)")

    args = parser.parse_args()

    if args.command == "list":
        print("Available benchmark circuits:")
        for c in CIRCUITS:
            print(f" - {c}")
    elif args.command == "run":
        success = run_circuit_cmd(args.circuit)
        sys.exit(0 if success else 1)
    elif args.command == "run-all":
        all_passed = True
        for c in CIRCUITS:
            passed = run_circuit_cmd(c)
            if not passed:
                all_passed = False
        sys.exit(0 if all_passed else 1)
    elif args.command == "dashboard":
        from labkit.dashboard import start_dashboard
        start_dashboard(args.port)
    elif args.command == "doctor":
        print("Running system doctor check...")
        import subprocess
        try:
            r = subprocess.run(["ngspice", "-v"], check=False, capture_output=True, text=True)
            print(f"[OK] ngspice found: {r.stdout.splitlines()[0] if r.stdout else 'available'}")
        except (OSError, subprocess.SubprocessError):
            print("[FAIL] ngspice not found in PATH.")
        print(f"[OK] Python version: {sys.version.split()[0]}")
        print(f"[OK] NumPy version: {np.__version__}")
        print(f"[OK] Matplotlib version: {matplotlib.__version__}")

if __name__ == "__main__":
    main()
