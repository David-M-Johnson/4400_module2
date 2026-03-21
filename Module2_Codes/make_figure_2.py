"""
make_figure_2.py
----------------
Figure 3 (paper): Co-60 and Na-22 spectra — two panels.

  Panel (a): Co-60 — pair production, escape peaks.
  Panel (b): Na-22 — source annihilation radiation.

All spectra are background-corrected with live-time-scaled subtraction and
placed on the shared display calibration derived from the bare Cs-137 photopeak.

Saves → figures/fig_co60.pdf
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from analysis_utils import (
    CO60_CSV,
    M_E_KEV,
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

# Co-60 physics constants
M_E     = M_E_KEV
E1_NNDC = 1173.228
E2_NNDC = 1332.492
E2_SE   = E2_NNDC - M_E          # single-escape: 821.5 keV
E2_DE   = E2_NNDC - 2 * M_E      # double-escape: 310.5 keV

# Na-22 physics constants
E_ANN_NNDC = 511.000
E_PP_NNDC  = 1274.537

# ---------------------------------------------------------------------------
# Load data
# ---------------------------------------------------------------------------

# Co-60
spec_co     = load_spectrum(CO60_CSV)
channels_co = spec_co.channels
counts_co_fit = spec_co.corrected_counts
counts_co_plot = spec_co.display_counts
energy_co   = ch_to_keV(channels_co)

mask_co  = (energy_co > 0) & (energy_co <= 1700)
E_co     = energy_co[mask_co]
C_co     = counts_co_plot[mask_co]

# Na-22
spec_na     = load_spectrum(NA22_CSV)
channels_na = spec_na.channels
counts_na_fit = spec_na.corrected_counts
counts_na_plot = spec_na.display_counts
energy_na   = ch_to_keV(channels_na)

mask_na  = (energy_na > 0) & (energy_na <= 1700)
E_na     = energy_na[mask_na]
C_na     = counts_na_plot[mask_na]

# ---------------------------------------------------------------------------
# Gaussian fits
# ---------------------------------------------------------------------------

# Co-60 peak 1
x1, y1       = channels_co[420:470].astype(float), counts_co_fit[420:470].astype(float)
popt1, pcov1 = curve_fit(gauss_bg, x1, y1, p0=[600, 440, 8, 200, 0], maxfev=20000)
E_peak1      = ch_to_keV(popt1[1])
sigma_E1     = CAL_SLOPE * np.sqrt(pcov1[1, 1])

# Co-60 peak 2
x2, y2       = channels_co[490:530].astype(float), counts_co_fit[490:530].astype(float)
popt2, pcov2 = curve_fit(gauss_bg, x2, y2, p0=[600, 508, 8, 100, 0], maxfev=20000)
E_peak2      = ch_to_keV(popt2[1])
sigma_E2     = CAL_SLOPE * np.sqrt(pcov2[1, 1])

# Na-22 annihilation peak
x_ann, y_ann       = channels_na[180:220].astype(float), counts_na_fit[180:220].astype(float)
popt_ann, pcov_ann = curve_fit(gauss_bg, x_ann, y_ann, p0=[2000, 198, 8, 200, 0], maxfev=20000)
E_ann_meas         = ch_to_keV(popt_ann[1])
sigma_E_ann        = CAL_SLOPE * np.sqrt(pcov_ann[1, 1])

# Na-22 photopeak
x_pp, y_pp         = channels_na[455:510].astype(float), counts_na_fit[455:510].astype(float)
popt_pp, pcov_pp   = curve_fit(gauss_bg, x_pp, y_pp, p0=[150, 477, 8, 50, 0], maxfev=20000)
E_pp_meas          = ch_to_keV(popt_pp[1])
sigma_E_pp         = CAL_SLOPE * np.sqrt(pcov_pp[1, 1])

print(f"Co-60 peak 1 (meas): {E_peak1:.1f} ± {sigma_E1:.1f} keV   (NNDC: {E1_NNDC:.1f} keV,  Δ = {E_peak1-E1_NNDC:+.1f} keV)")
print(f"Co-60 peak 2 (meas): {E_peak2:.1f} ± {sigma_E2:.1f} keV  (NNDC: {E2_NNDC:.1f} keV,  Δ = {E_peak2-E2_NNDC:+.1f} keV)")
print(f"Na-22 annihilation (meas): {E_ann_meas:.1f} ± {sigma_E_ann:.1f} keV  (NNDC: {E_ANN_NNDC:.1f} keV,  Δ = {E_ann_meas-E_ANN_NNDC:+.1f} keV)")
print(f"Na-22 photopeak    (meas): {E_pp_meas:.1f} ± {sigma_E_pp:.1f} keV  (NNDC: {E_PP_NNDC:.1f} keV,   Δ = {E_pp_meas-E_PP_NNDC:+.1f} keV)")
print(f"Background scale applied to {CO60_CSV}: {spec_co.background_scale:.8f}")
print(f"Background scale applied to {NA22_CSV}: {spec_na.background_scale:.8f}")

# ---------------------------------------------------------------------------
# Plot — two panels sharing x-axis
# ---------------------------------------------------------------------------

XMAX    = 1600
YTOP_CO = 2.0e3
YTOP_NA = 4.0e3

fig, (ax_co, ax_na) = plt.subplots(2, 1, figsize=(7, 6.0),
                                    sharex=True,
                                    gridspec_kw={'hspace': 0.06})

# ── Panel (a): Co-60 ────────────────────────────────────────────────────────

line_co, = ax_co.step(E_co, C_co, where='mid', lw=0.9, color="darkorchid",
                      label=r"$^{60}$Co")
line_co.set_clip_on(True)

# NNDC reference lines
ax_co.axvline(E1_NNDC, color="navy", lw=1.1, ls="--", alpha=0.85,
              label=f"$E_1^{{\\rm NNDC}}$ = {E1_NNDC:.0f} keV")
ax_co.axvline(E2_NNDC, color="navy", lw=1.3, ls="--", alpha=0.85,
              label=f"$E_2^{{\\rm NNDC}}$ = {E2_NNDC:.0f} keV")

# Escape peak predictions
ax_co.axvline(E2_SE, color="tomato",     lw=1.0, ls="-.", alpha=0.8,
              label=f"SE$_{{1332}}$ = {E2_SE:.0f} keV")
ax_co.axvline(E2_DE, color="darkorange", lw=1.0, ls="-.", alpha=0.8,
              label=f"DE$_{{1332}}$ = {E2_DE:.0f} keV")

# Measured centroid markers
ax_co.axvline(E_peak1, color="navy", lw=0.9, ls=":", alpha=0.6)
ax_co.axvline(E_peak2, color="navy", lw=0.9, ls=":", alpha=0.6)

# Annotations
ax_co.text(E_peak1 + 12, YTOP_CO * 0.97,
           f"Meas.\n{E_peak1:.0f}$\\pm${sigma_E1:.0f} keV\n"
           f"($\\Delta$ = {E_peak1-E1_NNDC:+.0f} keV)",
           va="top", ha="left", fontsize=7.5, color="navy")
ax_co.text(E_peak2 + 12, YTOP_CO * 0.97,
           f"Meas.\n{E_peak2:.0f}$\\pm${sigma_E2:.0f} keV\n"
           f"($\\Delta$ = {E_peak2-E2_NNDC:+.0f} keV)",
           va="top", ha="left", fontsize=7.5, color="navy")
ax_co.text(E2_SE + 8, YTOP_CO * 0.55, f"SE\n{E2_SE:.0f}",
           va="top", ha="left", fontsize=7.5, color="tomato")
ax_co.text(E2_DE + 8, YTOP_CO * 0.55, f"DE\n{E2_DE:.0f}",
           va="top", ha="left", fontsize=7.5, color="darkorange")

# Panel label
ax_co.text(0.02, 0.97, "(a)", transform=ax_co.transAxes,
           fontsize=10, fontweight='bold', va='top', ha='left')

ax_co.set_xlim(0, XMAX)
ax_co.set_ylim(0, YTOP_CO)
ax_co.set_ylabel(r"Counts ($\times 10^3$)", fontsize=11)
ax_co.yaxis.set_major_locator(ticker.MultipleLocator(1e3))
ax_co.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, _: f'{int(round(x / 1e3))}'))

for spine in ax_co.spines.values():
    spine.set_visible(True)
    spine.set_color('black')
ax_co.tick_params(axis='both', which='both', direction='out', top=False, right=False)
ax_co.legend(fontsize=7.5, framealpha=0.85, loc="upper right")

# ── Panel (b): Na-22 ────────────────────────────────────────────────────────

ax_na.step(E_na, C_na, where='mid', lw=0.9, color="seagreen",
           label=r"$^{22}$Na")

# NNDC reference lines
ax_na.axvline(E_ANN_NNDC, color="crimson", lw=1.1, ls="--", alpha=0.85,
              label=f"511.0 keV (NNDC)")
ax_na.axvline(E_PP_NNDC,  color="navy",    lw=1.1, ls="--", alpha=0.85,
              label=f"1274.5 keV (NNDC)")

# Measured centroid markers
ax_na.axvline(E_ann_meas, color="crimson", lw=0.9, ls=":", alpha=0.65)
ax_na.axvline(E_pp_meas,  color="navy",    lw=0.9, ls=":", alpha=0.65)

# Annotations
ax_na.text(E_ann_meas + 10, YTOP_NA * 0.97,
           f"Meas. {E_ann_meas:.0f}$\\pm${sigma_E_ann:.1f} keV\n"
           f"($\\Delta$ = {E_ann_meas - E_ANN_NNDC:+.0f} keV)",
           va="top", ha="left", fontsize=7.5, color="crimson")
ax_na.text(E_pp_meas + 10, YTOP_NA * 0.97,
           f"Meas. {E_pp_meas:.0f}$\\pm${sigma_E_pp:.1f} keV\n"
           f"($\\Delta$ = {E_pp_meas - E_PP_NNDC:+.1f} keV)",
           va="top", ha="left", fontsize=7.5, color="navy")

# Panel label
ax_na.text(0.02, 0.97, "(b)", transform=ax_na.transAxes,
           fontsize=10, fontweight='bold', va='top', ha='left')

ax_na.set_ylim(0, YTOP_NA)
ax_na.set_xlabel("Energy (keV)", fontsize=11)
ax_na.set_ylabel(r"Counts ($\times 10^3$)", fontsize=11)
ax_na.yaxis.set_major_locator(ticker.MultipleLocator(1e3))
ax_na.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, _: f'{int(round(x / 1e3))}'))
ax_na.xaxis.set_major_locator(ticker.MultipleLocator(200))

for spine in ax_na.spines.values():
    spine.set_visible(True)
    spine.set_color('black')
ax_na.tick_params(axis='both', which='both', direction='out', top=False, right=False)
ax_na.legend(fontsize=7.5, framealpha=0.85, loc="upper right")

# ---------------------------------------------------------------------------
# Save
# ---------------------------------------------------------------------------

plt.savefig(FIG_DIR / "fig_co60.pdf", dpi=200, bbox_inches='tight')
print(f"Saved → {FIG_DIR / 'fig_co60.pdf'}")
plt.close()
