"""Create an overlay plot of the corrected source spectra plus background.

This figure is intentionally kept separate from the report assets. Each
spectrum is area-normalized within the plotting window so spectra with very
different acquisition statistics remain visible on the same axes.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np
from scipy.ndimage import gaussian_filter1d

from analysis_utils import (
    BACKGROUND_CSV,
    CO60_CSV,
    CS_CSV,
    CS_TA_CSV,
    NA22_CSV,
    display_calibration,
    load_spectrum,
)
from plot_style import use_computer_modern


use_computer_modern()

HERE = Path(__file__).parent
FIG_DIR = HERE / "figures"
FIG_DIR.mkdir(exist_ok=True)

OUTPUT_PNG = FIG_DIR / "overlay_all_spectra.png"
OUTPUT_PDF = FIG_DIR / "overlay_all_spectra.pdf"

ENERGY_MAX_KEV = 1800
SMOOTH_SIGMA = 2

DISPLAY_CAL = display_calibration()

SPECTRA = [
    (CS_CSV, "Cs-137", "#1f4e79"),
    (CS_TA_CSV, "Cs-137 + Ta backing", "#cc7a00"),
    (NA22_CSV, "Na-22", "#2e8b57"),
    (CO60_CSV, "Co-60", "#7a3db8"),
    (BACKGROUND_CSV, "Background", "#555555"),
]

REFERENCE_LINES = [
    (511.0, "511"),
    (661.7, "662"),
    (1173.2, "1173"),
    (1274.5, "1275"),
    (1332.5, "1332"),
]


fig, ax = plt.subplots(figsize=(9.2, 5.6))

for filename, label, color in SPECTRA:
    spectrum = load_spectrum(filename)
    energy = DISPLAY_CAL.channel_to_energy(spectrum.channels)
    counts = spectrum.display_counts

    roi = (energy >= 0) & (energy <= ENERGY_MAX_KEV)
    energy = energy[roi]
    counts = counts[roi]

    total = counts.sum()
    if total <= 0:
        print(f"Skipping {filename}: zero counts in plotting window")
        continue

    normalized = counts / total
    smoothed = gaussian_filter1d(normalized, sigma=SMOOTH_SIGMA)
    ax.plot(energy, smoothed, lw=1.6, color=color, label=label)

for energy_kev, short_label in REFERENCE_LINES:
    ax.axvline(energy_kev, color="0.6", lw=0.8, ls="--", alpha=0.5)
    ax.text(
        energy_kev + 5,
        0.985,
        short_label,
        transform=ax.get_xaxis_transform(),
        rotation=90,
        va="top",
        ha="left",
        fontsize=7.5,
        color="0.45",
    )

ax.set_xlim(0, ENERGY_MAX_KEV)
ax.set_xlabel("Energy (keV)", fontsize=12)
ax.set_ylabel("Normalised counts  (counts / total counts)", fontsize=11)
ax.set_title(
    rf"Overlay of Background-Corrected Spectra  [$E = {DISPLAY_CAL.slope:.4f}\,\mathrm{{keV/ch}}\times C$]",
    fontsize=12,
    pad=10,
)

ax.yaxis.set_major_formatter(ticker.ScalarFormatter(useMathText=True))
ax.ticklabel_format(axis="y", style="sci", scilimits=(0, 0))
ax.xaxis.set_major_locator(ticker.MultipleLocator(200))
ax.xaxis.set_minor_locator(ticker.AutoMinorLocator())
ax.yaxis.set_minor_locator(ticker.AutoMinorLocator())
ax.tick_params(which="both", direction="in", top=True, right=True)

ax.legend(fontsize=9.5, framealpha=0.9, loc="upper right")

plt.tight_layout()
plt.savefig(OUTPUT_PNG, dpi=180)
plt.savefig(OUTPUT_PDF)
print(f"Saved → {OUTPUT_PNG}")
print(f"Saved → {OUTPUT_PDF}")
plt.close()
