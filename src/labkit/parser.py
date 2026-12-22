import numpy as np
from typing import Dict, Any, List, Tuple

class NgspiceParser:
    """Parses ngspice wrdata output and simulation logs into structured numpy arrays."""

    @staticmethod
    def parse_wrdata(file_content: str) -> Dict[str, np.ndarray]:
        """
        Parses an ngspice wrdata export file.
        Format:
        Row 1: sweep_val  vec1_re  vec1_im  vec2_re  vec2_im ...
        Returns a dict of vector names mapped to numpy arrays (complex for AC, float for transient/DC).
        """
        lines = [line.strip() for line in file_content.splitlines() if line.strip()]
        if not lines:
            return {}

        data_rows = []
        for line in lines:
            # Handle possible scientific notation tokens
            tokens = line.split()
            try:
                vals = [float(t) for t in tokens]
                if vals:
                    data_rows.append(vals)
            except ValueError:
                continue

        if not data_rows:
            return {}

        arr = np.array(data_rows)
        ncols = arr.shape[1]

        # Column 0 is always the independent sweep variable (time, freq, or sweep source)
        results = {"sweep": arr[:, 0]}

        # If ncols is 3 (sweep + 1 complex vector: re, im) or generally 1 sweep + pairs
        if (ncols - 1) % 2 == 0:
            # Complex data (AC analysis)
            num_vectors = (ncols - 1) // 2
            for i in range(num_vectors):
                re_col = 1 + 2 * i
                im_col = 2 + 2 * i
                complex_vals = arr[:, re_col] + 1j * arr[:, im_col]
                results[f"vec_{i+1}"] = complex_vals
        else:
            # Real data (Transient or DC sweep)
            for i in range(1, ncols):
                results[f"vec_{i}"] = arr[:, i]

        return results

    @staticmethod
    def extract_operating_point(stdout: str) -> Dict[str, float]:
        """Extracts operating point node voltages and branch currents from ngspice stdout."""
        op_data = {}
        in_op = False
        for line in stdout.splitlines():
            if "Operating Point" in line or "device" in line.lower() and "model" in line.lower():
                in_op = True
            # Match lines like "v(out) = 5.00000e+00" or "v1#branch = -1.20000e-03"
            if "=" in line:
                parts = line.split("=")
                for part in parts:
                    # Look for token pairs
                    pass
            tokens = line.split()
            for i, token in enumerate(tokens):
                if token == "=" and i > 0 and i + 1 < len(tokens):
                    key = tokens[i-1].strip()
                    try:
                        val = float(tokens[i+1].strip())
                        op_data[key] = val
                    except ValueError:
                        pass
        return op_data
