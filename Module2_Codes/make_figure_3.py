"""
make_figure_3.py
----------------
Figure 3: Na-22 spectrum.
Background-corrected Na-22 spectrum on the shared Cs-137 display calibration.

Saves → figures/fig_na22.pdf
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from analysis_utils import (
    NA22_CSV,
    display_calibration,
    gauss_bg,
    load_spectrum,
)
from plot_style import use_computer_modern
use_computer_modern()
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np
from scipy.optimize import curve_fit

# ---------------------------------------------------------------------------
# Paths and calibration
# ---------------------------------------------------------------------------

HERE     = Path(__file__).parent
FIG_DIR  = HERE / "figures"
FIG_DIR.mkdir(exist_ok=True)

DISPLAY_CAL = display_calibration()
CAL_SLOPE = DISPLAY_CAL.slope
CAL_INTERCEPT = DISPLAY_CAL.intercept

def ch_to_keV(ch):
    return CAL_SLOPE * ch + CAL_INTERCEPT

E_ANN_NNDC = 511.000
E_PP_NNDC  = 1274.537

# ---------------------------------------------------------------------------
# Load data
# ---------------------------------------------------------------------------

spec     = load_spectrum(NA22_CSV)
channels = spec.channels
counts_fit = spec.corrected_counts
counts_plot = spec.display_counts
energy   = ch_to_keV(channels)

mask  = (energy > 0) & (energy <= 1700)
E     = energy[mask]
C     = counts_plot[mask]

# ---------------------------------------------------------------------------
# Gaussian fits  (capture covariance for σ_E)
# ---------------------------------------------------------------------------

# Annihilation peak (channels 180–220)
x_ann, y_ann        = channels[180:220].astype(float), counts_fit[180:220].astype(float)
popt_ann, pcov_ann  = curve_fit(gauss_bg, x_ann, y_ann, p0=[2000, 198, 8, 200, 0], maxfev=20000)
E_ann_meas          = ch_to_keV(popt_ann[1])
sigma_E_ann         = CAL_SLOPE * np.sqrt(pcov_ann[1, 1])

# Na-22 photopeak (channels 455–510)
x_pp, y_pp          = channels[455:510].astype(float), counts_fit[455:510].astype(float)
popt_pp, pcov_pp    = curve_fit(gauss_bg, x_pp, y_pp, p0=[150, 477, 8, 50, 0], maxfev=20000)
E_pp_meas           = ch_to_keV(popt_pp[1])
sigma_E_pp          = CAL_SLOPE * np.sqrt(pcov_pp[1, 1])

print(f"Na-22 annihilation (meas): {E_ann_meas:.1f} ± {sigma_E_ann:.1f} keV  (NNDC: {E_ANN_NNDC:.1f} keV,  Δ = {E_ann_meas-E_ANN_NNDC:+.1f} keV)")
print(f"Na-22 photopeak    (meas): {E_pp_meas:.1f} ± {sigma_E_pp:.1f} keV  (NNDC: {E_PP_NNDC:.1f} keV,   Δ = {E_pp_meas-E_PP_NNDC:+.1f} keV)")
print(f"Background scale applied to {NA22_CSV}: {spec.background_scale:.8f}")

# ---------------------------------------------------------------------------
# Plot
# ---------------------------------------------------------------------------

fig, ax = plt.subplots(figsize=(7, 3.5))

YTOP = 2.8e4

ax.step(E, C, where='mid', lw=0.9, color="seagreen",
        label=r"$^{22}$Na")

# NNDC reference lines
ax.axvline(E_ANN_NNDC, color="crimson", lw=1.1, ls="--", alpha=0.85,
           label=f"511.0 keV  (annihilation, NNDC)")
ax.axvline(E_PP_NNDC,  color="navy",    lw=1.1, ls="--", alpha=0.85,
           label=f"1274.5 keV  ($^{{22}}$Na photopeak, NNDC)")

# Measured centroid markers
ax.axvline(E_ann_meas, color="crimson", lw=0.9, ls=":", alpha=0.65)
ax.axvline(E_pp_meas,  color="navy",    lw=0.9, ls=":", alpha=0.65)

# Annotations with ±σ
ytop = YTOP
ax.text(E_ann_meas + 10, ytop * 0.97,
        f"Meas. {E_ann_meas:.0f} $\\pm$ {sigma_E_ann:.1f} keV\n($\\Delta$ = {E_ann_meas - E_ANN_NNDC:+.0f} keV)",
        va="top", ha="left", fontsize=7.5, color="crimson")
ax.text(E_pp_meas + 10, ytop * 0.97,
        f"Meas. {E_pp_meas:.0f} $\\pm$ {sigma_E_pp:.1f} keV\n($\\Delta$ = {E_pp_meas - E_PP_NNDC:+.1f} keV)",
        va="top", ha="left", fontsize=7.5, color="navy")

ax.set_xlim(0, 1700)
ax.set_ylim(0, YTOP)
ax.set_xlabel("Energy (keV)", fontsize=12)
ax.set_ylabel(r"Counts ($\times 10^3$)", fontsize=12)

ax.xaxis.set_major_locator(ticker.MultipleLocator(200))
ax.yaxis.set_major_locator(ticker.MultipleLocator(5e3))
ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, _: f'{int(round(x / 1e3))}'))
for spine in ax.spines.values():
    spine.set_visible(True)
    spine.set_color('black')
ax.tick_params(axis='both', which='both', direction='out', top=False, right=False)
ax.legend(fontsize=9, framealpha=0.85, loc="upper right")

plt.tight_layout()
outpath = FIG_DIR / "fig_na22.pdf"
plt.savefig(outpath, dpi=200)
print(f"Saved → {outpath}")
plt.close()
