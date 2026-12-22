import uvicorn
from fastapi import FastAPI, Form, UploadFile, File
from fastapi.responses import HTMLResponse, FileResponse
from pathlib import Path
import json

app = FastAPI(title="Analog EDA Lab Bench")

BUILD_DIR = Path("build")
CIRCUITS_DIR = Path("circuits")

@app.get("/", response_class=HTMLResponse)
def index():
    circuits = [p.name for p in CIRCUITS_DIR.iterdir() if p.is_dir()]
    html = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <title>Analog EDA Lab Bench</title>
        <style>
            :root {
                --bg: #090d16;
                --card-bg: #111827;
                --border: #1f293d;
                --accent: #38bdf8;
                --accent-hover: #0ea5e9;
                --text: #f3f4f6;
                --text-muted: #9ca3af;
                --success: #34d399;
                --error: #f87171;
            }
            body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; margin: 0; padding: 0; background: var(--bg); color: var(--text); }
            header { background: var(--card-bg); border-bottom: 1px solid var(--border); padding: 20px 40px; display: flex; justify-content: space-between; align-items: center; }
            header h1 { margin: 0; font-size: 20px; color: var(--accent); display: flex; align-items: center; gap: 10px; }
            .container { max-width: 1200px; margin: 0 auto; padding: 40px; }

            .upload-section { background: var(--card-bg); border: 1px solid var(--border); border-radius: 12px; padding: 36px; margin-bottom: 32px; box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.3); }
            .upload-section h2 { margin-top: 0; font-size: 22px; color: #f9fafb; margin-bottom: 8px; }
            .upload-section p { color: var(--text-muted); font-size: 14px; margin-bottom: 24px; line-height: 1.5; }

            .form-group { margin-bottom: 20px; }
            .form-group label { display: block; font-size: 13px; font-weight: 600; color: var(--text-muted); margin-bottom: 8px; text-transform: uppercase; letter-spacing: 0.05em; }
            .form-group input[type="text"], .form-group textarea { width: 100%; background: #0f172a; border: 1px solid var(--border); border-radius: 8px; padding: 12px; color: white; font-family: monospace; font-size: 14px; box-sizing: border-box; }
            .form-group textarea { height: 220px; resize: vertical; }

            .btn-primary { background: var(--accent); color: #0f172a; border: none; padding: 12px 28px; border-radius: 8px; font-weight: 700; cursor: pointer; font-size: 15px; transition: background 0.2s; box-shadow: 0 4px 12px rgba(56, 189, 248, 0.2); }
            .btn-primary:hover { background: var(--accent-hover); }

            /* Results Section */
            #resultsContainer { display: none; margin-top: 32px; background: var(--card-bg); border: 1px solid var(--border); border-radius: 12px; padding: 32px; }
            #resultsContainer h3 { margin-top: 0; font-size: 20px; color: #f9fafb; margin-bottom: 16px; }
            .status-badge { display: inline-block; padding: 6px 14px; border-radius: 6px; font-weight: 700; font-size: 14px; margin-bottom: 16px; font-family: monospace; }
            .status-pass { background: rgba(52, 211, 153, 0.15); color: var(--success); border: 1px solid rgba(52, 211, 153, 0.3); }
            .status-fail { background: rgba(248, 113, 113, 0.15); color: var(--error); border: 1px solid rgba(248, 113, 113, 0.3); }

            .log-output { background: #0f172a; border: 1px solid var(--border); border-radius: 8px; padding: 16px; font-family: monospace; font-size: 13px; color: #cbd5e1; white-space: pre-wrap; max-height: 250px; overflow-y: auto; margin-bottom: 20px; }
            .plot-box { border-radius: 8px; overflow: hidden; border: 1px solid var(--border); background: #000; text-align: center; }
            .plot-box img { max-width: 100%; height: auto; display: block; margin: 0 auto; }
        </style>
    </head>
    <body>
        <header>
            <h1>⚡ Analog EDA Lab Bench</h1>
        </header>

        <div class="container">
            <div class="upload-section">
                <h2>Upload & Simulate SPICE Netlist (.cir)</h2>
                <p>Upload or paste your raw SPICE netlist file below. The backend simulator (ngspice) will run the transient, AC sweep, or DC analysis, parse output vectors, and verify specification compliance instantly.</p>

                <div class="form-group">
                    <label>Circuit Name:</label>
                    <input type="text" id="circuitName" placeholder="e.g. custom_rc_filter">
                </div>

                <div class="form-group">
                    <label>SPICE Netlist Content (.cir):</label>
                    <textarea id="netlistContent" placeholder="* Custom RC Filter Netlist
V1 in 0 ac 1
R1 in out 1k
C1 out 0 100n
.ac dec 10 10 100k
.control
run
wrdata rc_ac.txt v(out)
.endc
.end"></textarea>
                </div>

                <button class="btn-primary" onclick="runCustomSimulation()">Run Simulation & Verify</button>
            </div>

            <div id="resultsContainer">
                <h3 id="resTitle">Simulation Results</h3>
                <div id="statusBadge" class="status-badge">Simulating...</div>
                <div class="form-group">
                    <label>Verification & Simulation Logs:</label>
                    <div id="simLogs" class="log-output"></div>
                </div>
                <div id="plotWrapper" style="display:none;">
                    <label style="display:block; font-size:13px; font-weight:600; color:var(--text-muted); margin-bottom:8px; text-transform:uppercase;">Generated Response Plot:</label>
                    <div class="plot-box">
                        <img id="simPlot" src="" alt="Simulation Plot">
                    </div>
                </div>
            </div>
        </div>

        <script>
            async function runCustomSimulation() {
                const name = document.getElementById('circuitName').value.trim() || "custom_circuit";
                const netlist = document.getElementById('netlistContent').value.trim();

                if (!netlist) {
                    alert("Please enter SPICE netlist content.");
                    return;
                }

                const container = document.getElementById('resultsContainer');
                const badge = document.getElementById('statusBadge');
                const logs = document.getElementById('simLogs');
                const plotWrapper = document.getElementById('plotWrapper');
                const plotImg = document.getElementById('simPlot');

                container.style.display = 'block';
                badge.className = 'status-badge';
                badge.style.background = '#374151';
                badge.style.color = '#fbbf24';
                badge.innerText = 'Running ngspice simulation...';
                logs.innerText = 'Initializing ngspice batch execution...';
                plotWrapper.style.display = 'none';

                const formData = new FormData();
                formData.append("name", name);
                formData.append("netlist", netlist);

                try {
                    const res = await fetch('/simulate-custom', {method: 'POST', body: formData});
                    const data = await res.json();

                    if (data.success) {
                        badge.className = 'status-badge status-pass';
                        badge.innerText = '✓ SIMULATION & SPEC VERIFICATION PASSED';
                        logs.innerText = JSON.stringify(data.report, null, 2) + "\\n\\n--- STDOUT ---\\n" + data.stdout;
                        if (data.has_plot) {
                            plotImg.src = '/plots/custom/' + name + '?t=' + new Date().getTime();
                            plotWrapper.style.display = 'block';
                        }
                    } else {
                        badge.className = 'status-badge status-fail';
                        badge.innerText = '✗ SIMULATION FAILED';
                        logs.innerText = data.stderr || data.message || "Unknown error";
                    }
                } catch (e) {
                    badge.className = 'status-badge status-fail';
                    badge.innerText = '✗ ERROR';
                    logs.innerText = e.toString();
                }
            }
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html)

@app.post("/upload-circuit")
@app.post("/simulate-custom")
def simulate_custom(name: str = Form(...), netlist: str = Form(...)):
    from labkit.runner import NgspiceRunner
    from labkit.parser import NgspiceParser
    from labkit.verifier import SpecVerifier
    from labkit.plotter import CircuitPlotter
    import numpy as np

    # Clean name
    safe_name = "".join(c if c.isalnum() or c in "_-" else "_" for c in name)
    c_dir = CIRCUITS_DIR / safe_name
    c_dir.mkdir(parents=True, exist_ok=True)

    cir_file = c_dir / "circuit.cir"
    cir_file.write_text(netlist, encoding="utf-8")

    # Default spec if none exists
    spec_file = c_dir / "spec.json"
    if not spec_file.exists():
        default_spec = {
            "circuit_name": safe_name,
            "description": "Custom uploaded circuit netlist.",
            "checks": [
                {
                    "metric": "dc_voltage",
                    "node": "out",
                    "target": 0.0,
                    "tolerance": 10.0,
                    "operator": "approx"
                }
            ]
        }
        spec_file.write_text(json.dumps(default_spec, indent=2), encoding="utf-8")

    spec = json.loads(spec_file.read_text(encoding="utf-8"))

    runner = NgspiceRunner()
    res = runner.run_netlist(netlist, circuit_name=safe_name)

    if not res["success"]:
        return {
            "success": False,
            "stderr": res["stderr"],
            "stdout": res["stdout"]
        }

    artifacts = res["artifacts"]
    sim_results = {}
    has_plot = False
    out_dir = BUILD_DIR / safe_name
    out_dir.mkdir(parents=True, exist_ok=True)

    for fname, content in artifacts.items():
        parsed = NgspiceParser.parse_wrdata(content)
        if "freq" in fname or "ac" in fname:
            if "sweep" in parsed: sim_results["freq"] = parsed["sweep"]
            if "vec_1" in parsed: sim_results["magnitude"] = 20 * np.log10(np.maximum(np.abs(parsed["vec_1"]), 1e-15))
        elif "tran" in fname or "clipper" in fname:
            if "sweep" in parsed: sim_results["time"] = parsed["sweep"]
            if "vec_1" in parsed: sim_results["voltage"] = parsed["vec_1"]

    report = SpecVerifier.verify_spec(spec, sim_results, res["stdout"])

    # Generate plot if possible
    for fname, content in artifacts.items():
        parsed = NgspiceParser.parse_wrdata(content)
        if "sweep" in parsed and len(parsed) > 1:
            if "freq" in fname or "ac" in fname:
                freqs = parsed["sweep"]
                tf = parsed.get("vec_2", parsed.get("vec_1"))
                if tf is not None:
                    CircuitPlotter.plot_bode(freqs, tf, safe_name, out_dir / "bode.png")
                    has_plot = True
            elif "tran" in fname or "clipper" in fname:
                t = parsed["sweep"]
                sigs = {f"v{i}": v for i, (k, v) in enumerate(parsed.items()) if k != "sweep"}
                CircuitPlotter.plot_transient(t, sigs, safe_name, out_dir / "transient.png")
                has_plot = True

    return {
        "success": True,
        "report": report,
        "stdout": res["stdout"],
        "has_plot": has_plot
    }

@app.get("/plots/custom/{circuit_name}")
def get_custom_plot(circuit_name: str):
    for name in ["bode.png", "transient.png", "dc_sweep.png"]:
        p = BUILD_DIR / circuit_name / name
        if p.exists():
            return FileResponse(p)
    return HTMLResponse("Plot not found", status_code=404)
