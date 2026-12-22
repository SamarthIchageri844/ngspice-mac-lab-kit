# ngspice-mac-lab-kit ⚡

[![CI](https://github.com/SamarthIchageri844/ngspice-mac-lab-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/SamarthIchageri844/ngspice-mac-lab-kit/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/downloads/)
[![EDA: ngspice](https://img.shields.io/badge/EDA-ngspice-orange.svg)](https://ngspice.sourceforge.io/)

A production-grade, cross-platform (Apple Silicon macOS / Linux / Windows) Python + `ngspice` analog circuit lab kit with automated spec verification, publication-grade plotting, a FastAPI interactive web dashboard, and CI workflows.

---

## 🚀 Key Features

- **Automated SPICE Execution**: Robust subprocess runner executing `ngspice -b` in batch mode with timeout protection and artifact isolation.
- **Typed NumPy Parser**: Parses ngspice `wrdata` export files (real transient/DC and complex AC magnitude/phase pairs) into structured NumPy arrays.
- **Automated Spec Verifier**: Evaluates measurement compliance against target specifications (e.g. -3dB cutoff frequencies, closed-loop AC gain, DC operating points) with clear pass/fail status.
- **Publication-Grade Plotting**: Headless Matplotlib generator producing Bode plots (magnitude & phase), transient waveforms, and DC sweep response charts.
- **Interactive Web Dashboard**: FastAPI-powered web interface (`labkit dashboard`) allowing users to upload/paste custom SPICE netlists, run live simulations, view logs, and inspect response plots instantly.
- **Comprehensive Benchmarks**: Pre-configured production circuits including RC Lowpass, Loaded Voltage Divider, Diode Clipper, BJT Common Emitter Amplifier, Inverting Op-Amp, RLC Bandpass, Active Sallen-Key Filter, and Colpitts Oscillator.

---

## 📂 Repository Architecture

```text
ngspice-mac-lab-kit/
├── README.md
├── LICENSE                          # MIT
├── pyproject.toml                   # Python 3.11+, dependencies, CLI entry point `labkit`
├── .github/workflows/ci.yml         # CI pipeline (lint + pytest + ngspice)
├── scripts/
│   └── doctor_macos.sh              # System diagnostic script (arm64, brew, ngspice, python)
├── src/labkit/
│   ├── __init__.py
│   ├── cli.py                       # CLI interface (list, run, run-all, dashboard, doctor)
│   ├── runner.py                    # ngspice batch runner with timeout & artifact capture
│   ├── parser.py                    # Parses wrdata into typed NumPy arrays
│   ├── verifier.py                  # Automated spec evaluation engine
│   ├── plotter.py                   # Matplotlib generator for Bode/transient plots
│   └── dashboard.py                 # FastAPI interactive web dashboard backend
├── circuits/
│   ├── rc_lowpass/                  # RC Lowpass filter (-3dB cutoff verification)
│   ├── voltage_divider_load/        # Loaded voltage divider (DC operating point)
│   ├── diode_clipper/               # Diode clipping circuit (transient waveform)
│   ├── bjt_ce_amp/                  # BJT Common Emitter amplifier (midband gain)
│   ├── opamp_inverting/             # Inverting Op-Amp amplifier (closed-loop gain)
│   ├── rlc_bandpass/                # Series RLC resonant bandpass filter
│   ├── wien_oscillator/             # Wien Bridge sinusoidal oscillator
│   ├── active_lowpass/              # Sallen-Key Active Lowpass Filter
│   └── colpitts_oscillator/         # Colpitts LC Oscillator
└── tests/
    ├── test_parser.py               # Unit tests for parser
    ├── test_verifier.py             # Unit tests for spec verifier
    └── test_circuits_e2e.py         # End-to-end real simulation test suite
```

---

## 🛠️ Installation & Quick Start

### 1. Install System Dependencies (macOS)
```bash
brew install ngspice
```

### 2. Install Package in Editable Mode with Dependencies
```bash
python3 -m pip install -e ".[dev]"
```

### 3. Run System Doctor Check
```bash
labkit doctor
```

### 4. Launch the Interactive Web Dashboard
```bash
labkit dashboard
```
Open **[http://localhost:8000](http://localhost:8000)** in your browser to paste/upload custom SPICE netlists and run live simulations!

### 5. Run All CLI Benchmarks & Test Suite
```bash
labkit run-all
pytest tests/ -v
```

---

## 📄 License
Distributed under the MIT License. See [LICENSE](LICENSE) for details.
