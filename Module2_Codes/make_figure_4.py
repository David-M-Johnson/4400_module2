"""
make_figure_4.py
----------------
Figure 4: Low-energy spectra — Cs-137 with and without Ta backing.
The plotted axis uses the background-corrected bare-Cs photopeak calibration;
the low-energy offset arrow is estimated from the Cs backscatter cross-check.

Saves → figures/fig_xray.pdf
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from analysis_utils import (
    CS_CSV,
    CS_TA_CSV,
    backscatter_crosscheck_calibration,
    display_calibration,
    load_spectrum,
)
from plot_style import use_computer_modern
use_computer_modern()
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np

# ---------------------------------------------------------------------------
# Paths and calibration
# ---------------------------------------------------------------------------

HERE     = Path(__file__).parent
FIG_DIR  = HERE / "figures"
FIG_DIR.mkdir(exist_ok=True)

DISPLAY_CAL = display_calibration()
OFFSET_CHECK_CAL = backscatter_crosscheck_calibration()
CAL_SLOPE = DISPLAY_CAL.slope
CAL_INTERCEPT = DISPLAY_CAL.intercept

def ch_to_keV(ch):
    return CAL_SLOPE * ch + CAL_INTERCEPT


def display_energy_of_true_feature(true_energy_kev):
    """Map a true low-energy line through the offset-check channel model."""

    ch_true = (
        true_energy_kev - OFFSET_CHECK_CAL.intercept
    ) / OFFSET_CHECK_CAL.slope
    return ch_to_keV(ch_true)

# Known fluorescence energies (keV) — TRUE physics values
TA_K_ALPHA = 57.53
TA_K_BETA  = 65.22
BA_K_ALPHA = 32.06

E_TA_ON_AXIS = display_energy_of_true_feature(TA_K_ALPHA)

# ---------------------------------------------------------------------------
# Load and normalise to photopeak area
# ---------------------------------------------------------------------------

spec_cs  = load_spectrum(CS_CSV)
spec_ta  = load_spectrum(CS_TA_CSV)

channels = spec_cs.channels
c_cs_fit = spec_cs.corrected_counts
c_ta_fit = spec_ta.corrected_counts
c_cs_plot = spec_cs.display_counts
c_ta_plot = spec_ta.display_counts
energy   = ch_to_keV(channels)

norm_cs  = c_cs_plot[230:271].sum()
norm_ta  = c_ta_plot[230:271].sum()
c_cs_n   = c_cs_plot / norm_cs
c_ta_n   = c_ta_plot / norm_ta

# Display range: 0–250 keV
mask   = (energy >= 0) & (energy <= 250)
E_plot = energy[mask]

# Raw counts in the display range
raw_cs = c_cs_fit[mask]
raw_ta = c_ta_fit[mask]

# Normalised counts in display range (raw, no smoothing)
cs_n = c_cs_n[mask]
ta_n = c_ta_n[mask]

# Ratio from raw normalised counts
with np.errstate(divide="ignore", invalid="ignore"):
    ratio_raw = np.where(cs_n > 0, ta_n / cs_n, np.nan)

# ---------------------------------------------------------------------------
# Plot
# ---------------------------------------------------------------------------

YTOP = 0.06

fig, axes = plt.subplots(2, 1, figsize=(7, 4.8),
                          gridspec_kw={"height_ratios": [3, 1.3]},
                          sharex=True)
ax  = axes[0]
ax2 = axes[1]

# --- Main panel ---

ax.step(E_plot, cs_n, where='mid', lw=0.9, color="steelblue",
        label=r"Cs-137 (no backing)")
ax.step(E_plot, ta_n, where='mid', lw=0.9, color="darkorange",
        label=r"Cs-137 + Ta backing")

# True-energy reference lines (dashed)
for x_ref, label_str, col in [
    (BA_K_ALPHA, f"Ba $K_\\alpha$  {BA_K_ALPHA:.0f} keV (true)", "steelblue"),
    (TA_K_ALPHA, f"Ta $K_\\alpha$  {TA_K_ALPHA:.0f} keV (true)", "darkorange"),
    (TA_K_BETA,  f"Ta $K_\\beta$   {TA_K_BETA:.0f} keV (true)",  "saddlebrown"),
]:
    ax.axvline(x_ref, color=col, lw=0.9, ls="--", alpha=0.7)
    ax.text(x_ref + 1.2, YTOP * 0.97,
            label_str, va="top", ha="left", fontsize=6.5, color=col,
            transform=ax.transData)

# Arrow showing where Ta Kα actually appears on this displayed axis.
ax.annotate(
    "",
    xy=(E_TA_ON_AXIS, YTOP * 0.50),
    xytext=(TA_K_ALPHA, YTOP * 0.50),
    arrowprops=dict(
        arrowstyle="->",
        color="darkorange",
        lw=1.0,
        connectionstyle="arc3,rad=-0.2",
    ),
)
ax.text(
    (TA_K_ALPHA + E_TA_ON_AXIS) / 2,
    YTOP * 0.46,
    f"ADC offset\n+{E_TA_ON_AXIS - TA_K_ALPHA:.0f} keV",
    ha="center",
    va="top",
    fontsize=6.5,
    color="darkorange",
)

ax.set_ylabel("Norm. counts  (per photopeak area)", fontsize=10)
ax.legend(fontsize=8.5, framealpha=0.85, loc="upper right")
ax.set_ylim(0.0, YTOP)
ax.yaxis.set_major_formatter(ticker.ScalarFormatter(useMathText=True))
ax.ticklabel_format(axis="y", style="sci", scilimits=(0, 0))
ax.tick_params(which="both", direction="in", top=True, right=True)
ax.xaxis.set_minor_locator(ticker.AutoMinorLocator())
ax.yaxis.set_minor_locator(ticker.AutoMinorLocator())

# --- Ratio panel ---

ax2.step(E_plot, np.where(np.isfinite(ratio_raw), ratio_raw, 1.0),
         where='mid', lw=0.9, color="slategrey")
ax2.axhline(1.0, color="black", lw=0.8, ls="--", alpha=0.5)
ax2.set_ylim(0.7, 1.3)
ax2.set_xlim(0, 250)
ax2.set_xlabel(
    rf"Energy (keV)  $[E = {CAL_SLOPE:.4f}\,\mathrm{{keV/ch}}\times C]$",
    fontsize=10,
)
ax2.set_ylabel("Ta / No backing", fontsize=9)

for x_ref, col in [
    (BA_K_ALPHA, "steelblue"),
    (TA_K_ALPHA, "darkorange"),
    (TA_K_BETA, "saddlebrown"),
    (E_TA_ON_AXIS, "darkorange"),
]:
    ax2.axvline(x_ref, color=col, lw=0.8, ls="--" if x_ref < 70 else ":", alpha=0.6)

ax2.tick_params(which="both", direction="in", top=True, right=True)
ax2.xaxis.set_minor_locator(ticker.AutoMinorLocator())
ax2.yaxis.set_minor_locator(ticker.AutoMinorLocator())

plt.tight_layout(h_pad=0.3)
outpath = FIG_DIR / "fig_xray.pdf"
plt.savefig(outpath, dpi=200)
print(f"Saved → {outpath}")
print(f"Background scale applied to {CS_CSV}: {spec_cs.background_scale:.8f}")
print(f"Background scale applied to {CS_TA_CSV}: {spec_ta.background_scale:.8f}")
print(f"Note: Ta Kα (57.5 keV) is expected near {E_TA_ON_AXIS:.1f} keV on this displayed axis.")
plt.close()
