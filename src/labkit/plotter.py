import matplotlib
matplotlib.use('Agg') # Headless backend
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path
from typing import Dict, Any, Optional

class CircuitPlotter:
    """Generates publication-grade plots for AC Bode, transient waveforms, and DC sweeps."""

    @staticmethod
    def plot_bode(freqs: np.ndarray, transfer_func: np.ndarray, title: str, output_path: Path):
        """Generates a publication-grade Bode plot (Magnitude in dB and Phase in degrees)."""
        mag_db = 20 * np.log10(np.maximum(np.abs(transfer_func), 1e-15))
        phase_deg = np.angle(transfer_func, deg=True)

        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 6), sharex=True)

        ax1.semilogx(freqs, mag_db, color='#1f77b4', lw=2)
        ax1.set_ylabel('Magnitude (dB)', fontsize=11, fontweight='bold')
        ax1.set_title(f'Bode Plot: {title}', fontsize=12, fontweight='bold')
        ax1.grid(True, which="both", ls="--", alpha=0.5)

        ax2.semilogx(freqs, phase_deg, color='#ff7f0e', lw=2)
        ax2.set_xlabel('Frequency (Hz)', fontsize=11, fontweight='bold')
        ax2.set_ylabel('Phase (degrees)', fontsize=11, fontweight='bold')
        ax2.grid(True, which="both", ls="--", alpha=0.5)

        plt.tight_layout()
        output_path.parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(output_path, dpi=300)
        plt.close()

    @staticmethod
    def plot_transient(time: np.ndarray, signals: Dict[str, np.ndarray], title: str, output_path: Path):
        """Generates a clean transient waveform plot."""
        fig, ax = plt.subplots(figsize=(8, 4.5))

        for name, sig in signals.items():
            ax.plot(time * 1e3, sig, label=name, lw=1.8)

        ax.set_xlabel('Time (ms)', fontsize=11, fontweight='bold')
        ax.set_ylabel('Voltage (V)', fontsize=11, fontweight='bold')
        ax.set_title(f'Transient Analysis: {title}', fontsize=12, fontweight='bold')
        ax.grid(True, ls="--", alpha=0.5)
        ax.legend(frameon=True, facecolor='white', framealpha=0.9)

        plt.tight_layout()
        output_path.parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(output_path, dpi=300)
        plt.close()

    @staticmethod
    def plot_dc_sweep(sweep_var: np.ndarray, signals: Dict[str, np.ndarray], title: str, output_path: Path):
        """Generates a DC sweep response plot."""
        fig, ax = plt.subplots(figsize=(8, 4.5))

        for name, sig in signals.items():
            ax.plot(sweep_var, sig, label=name, lw=2)

        ax.set_xlabel('Sweep Variable', fontsize=11, fontweight='bold')
        ax.set_ylabel('Voltage / Current', fontsize=11, fontweight='bold')
        ax.set_title(f'DC Sweep: {title}', fontsize=12, fontweight='bold')
        ax.grid(True, ls="--", alpha=0.5)
        ax.legend(frameon=True, facecolor='white', framealpha=0.9)

        plt.tight_layout()
        output_path.parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(output_path, dpi=300)
        plt.close()
