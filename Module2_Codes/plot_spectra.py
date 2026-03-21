"""
plot_spectra.py
---------------
Loads the source spectra used in the project, applies the shared live-time-
scaled background subtraction, area-normalises each corrected spectrum, and
overlays them on a single figure with annotated NNDC reference lines.

A mild Gaussian smooth (sigma = 2 channels ≈ 5 keV) is applied for display
only — it does not affect the normalisation or any downstream analysis.
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from analysis_utils import (
    CO60_CSV,
    CO60_TA_CSV,
    CS_CSV,
    CS_TA_CSV,
    NA22_CSV,
    display_calibration,
    load_spectrum,
)
from plot_style import use_computer_modern
use_computer_modern()
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np
from scipy.ndimage import gaussian_filter1d

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

DATA_DIR   = Path(__file__).parent / "Module2_Data"
OUTPUT_PNG = DATA_DIR / "spectra_normalized.png"
DISPLAY_CAL = display_calibration()

ENERGY_MAX_KEV = 2000   # all relevant peaks for Cs-137, Co-60, Na-22 lie here
SMOOTH_SIGMA   = 2      # Gaussian sigma in channels (~5 keV FWHM) — display only

SOURCE_FILES = [
    CS_CSV,
    CS_TA_CSV,
    CO60_CSV,
    CO60_TA_CSV,
    NA22_CSV,
]

LABELS = {
    CS_CSV: "Cs-137",
    CS_TA_CSV: "Cs-137 + Ta backing",
    CO60_CSV: "Co-60",
    CO60_TA_CSV: "Co-60 + Ta backing",
    NA22_CSV: "Na-22",
}

# Known gamma lines from NNDC (energy in keV)
GAMMA_LINES = {
    "511.0\n(annihilation)": 511.0,
    "661.7\n(Cs-137)":       661.7,
    "1173.2\n(Co-60)":      1173.2,
    "1274.5\n(Na-22)":      1274.5,
    "1332.5\n(Co-60)":      1332.5,
}

# ---------------------------------------------------------------------------
# Load and normalise
# ---------------------------------------------------------------------------

fig, ax = plt.subplots(figsize=(13, 6))

for filename in SOURCE_FILES:
    label = LABELS[filename]
    spectrum = load_spectrum(filename)
    energy = DISPLAY_CAL.channel_to_energy(spectrum.channels)
    counts = spectrum.display_counts
    roi = energy <= ENERGY_MAX_KEV
    energy = energy[roi]
    counts = counts[roi]

    total = counts.sum()
    if total == 0:
        print(f"  Skipping {filename}: zero corrected counts in ROI")
        continue

    # Area normalisation
    norm = counts / total

    # Mild Gaussian smoothing for visual clarity
    smoothed = gaussian_filter1d(norm, sigma=SMOOTH_SIGMA)

    ax.plot(energy, smoothed, lw=1.3, label=label)

# ---------------------------------------------------------------------------
# Annotate NNDC reference lines
# ---------------------------------------------------------------------------

y_top = ax.get_ylim()[1]

for annotation, energy_kev in GAMMA_LINES.items():
    ax.axvline(energy_kev, color="grey", lw=0.9, ls="--", alpha=0.55)
    ax.text(
        energy_kev + 6, y_top * 0.98,
        annotation,
        rotation=90, va="top", ha="left",
        fontsize=7.5, color="dimgrey",
        transform=ax.transData,
    )

# ---------------------------------------------------------------------------
# Axes, legend, layout
# ---------------------------------------------------------------------------

ax.set_xlim(0, ENERGY_MAX_KEV)
ax.set_xlabel("Energy (keV)", fontsize=13)
ax.set_ylabel("Normalised counts  (counts / total counts)", fontsize=12)
ax.set_title(
    rf"Background-Corrected Gamma Spectra  [$E = {DISPLAY_CAL.slope:.4f}\,\mathrm{{keV/ch}}\times C$]",
    fontsize=13,
    pad=10,
)

ax.yaxis.set_major_formatter(ticker.ScalarFormatter(useMathText=True))
ax.ticklabel_format(axis="y", style="sci", scilimits=(0, 0))
ax.xaxis.set_minor_locator(ticker.AutoMinorLocator())
ax.yaxis.set_minor_locator(ticker.AutoMinorLocator())
ax.tick_params(which="both", direction="in", top=True, right=True)

ax.legend(fontsize=10, framealpha=0.75, loc="upper right")

plt.tight_layout()
plt.savefig(OUTPUT_PNG, dpi=150)
print(f"Saved → {OUTPUT_PNG}")
plt.close()
