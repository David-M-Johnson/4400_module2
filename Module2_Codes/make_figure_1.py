"""
make_figure_1.py
----------------
Background-corrected Cs-137 spectrum using ``Cs_137_new.csv``.
The displayed energy axis is calibrated from the background-corrected Cs-137
photopeak with the report convention ``b = 0``.

Compton edge method:
  The kinematic step at E_CE is broadened by detector resolution into a smooth
  rolloff.  The inflection point of that rolloff — i.e., the minimum of the
  first derivative d(Counts)/dC of the Gaussian-smoothed (σ=5 ch) spectrum —
  approximates the kinematic endpoint.  The inflection-method systematic
  uncertainty is estimated as ±FWHM(E_CE)/2 ≈ ±20 keV.

Pb K fluorescence (housing):
  Pb Kα (74.8 keV) and Pb Kβ (84.8 keV) are shaded at their true energies.

Saves → figures/fig_cs137.pdf
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from analysis_utils import (
    CS_CSV,
    CS137_GAMMA_KEV,
    M_E_KEV,
    display_calibration,
    fit_gauss_bg,
    gauss_bg,
    load_spectrum,
)
from plot_style import use_computer_modern
use_computer_modern()
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import curve_fit

# ---------------------------------------------------------------------------
# Paths and calibration
# ---------------------------------------------------------------------------

HERE     = Path(__file__).parent
FIG_DIR  = HERE / "figures"
FIG_DIR.mkdir(exist_ok=True)

DISPLAY_CAL = display_calibration()
SPECTRUM = load_spectrum(CS_CSV)
CAL_SLOPE = DISPLAY_CAL.slope
CAL_INTERCEPT = DISPLAY_CAL.intercept

def ch_to_keV(ch):
    return CAL_SLOPE * ch + CAL_INTERCEPT

M_E     = M_E_KEV
E_GAMMA = CS137_GAMMA_KEV
E_CE_TH = 2 * E_GAMMA**2 / M_E / (1 + 2 * E_GAMMA / M_E)   # 477.3 keV
E_BS_TH = E_GAMMA / (1 + 2 * E_GAMMA / M_E)                 # 184.3 keV

# Pb K fluorescence: shade at true energies on the axis
PB_K_ALPHA_TRUE = 74.82   # keV  (Pb Kα)
PB_K_BETA_TRUE  = 84.83   # keV  (Pb Kβ)

# ---------------------------------------------------------------------------
# Load data
# ---------------------------------------------------------------------------

channels = SPECTRUM.channels
counts_fit = SPECTRUM.corrected_counts
counts_plot = SPECTRUM.display_counts
energy   = ch_to_keV(channels)

mask  = (energy > 0) & (energy <= 800)
E     = energy[mask]
C     = counts_plot[mask]

# ---------------------------------------------------------------------------
# Gaussian fits
# ---------------------------------------------------------------------------

popt_pp, pcov_pp = fit_gauss_bg(
    channels,
    counts_fit,
    slice(230, 280),
    p0=[45000, 253, 8, 500, 0],
)
E_pp_meas  = ch_to_keV(popt_pp[1])
sigma_E_pp = CAL_SLOPE * np.sqrt(pcov_pp[1, 1])

x_bs, y_bs       = channels[55:105].astype(float), counts_fit[55:105].astype(float)
popt_bs, pcov_bs = curve_fit(gauss_bg, x_bs, y_bs, p0=[8000, 78, 12, 20000, 50], maxfev=20000)
E_bs_meas        = ch_to_keV(popt_bs[1])
sigma_E_bs       = CAL_SLOPE * np.sqrt(pcov_bs[1, 1])

# Compton edge: minimum of first derivative of σ=5-ch Gaussian-smoothed spectrum
# (inflection of the Compton rolloff ≈ kinematic endpoint; ±20 keV systematic)
big_smooth  = gaussian_filter1d(counts_fit.astype(float), sigma=5)
deriv       = np.gradient(big_smooth)
roi_ce      = (channels >= 160) & (channels <= 210)
ch_edge     = channels[roi_ce][np.argmin(deriv[roi_ce])]
E_edge_meas = ch_to_keV(ch_edge)
sigma_E_ce  = 20.0   # estimated systematic (half-FWHM at edge)

print(f"Photopeak  (meas): {E_pp_meas:.3f} ± {sigma_E_pp:.2f} keV")
print(f"Backscatter(meas): {E_bs_meas:.1f} ± {sigma_E_bs:.1f} keV")
print(f"Compton edge(meas): {E_edge_meas:.1f} ± {sigma_E_ce:.0f} keV (syst.)")
print(f"Background scale applied to {CS_CSV}: {SPECTRUM.background_scale:.8f}")

# ---------------------------------------------------------------------------
# Plot
# ---------------------------------------------------------------------------

YTOP = 7e4   # fixed y ceiling for clean ticks

AXIS_LABEL_FS = 10
TICK_LABEL_FS = 10
ANNOTATION_FS = 10.5
LEGEND_FS = 10.5

fig, ax = plt.subplots(figsize=(5.6, 3.8))

SPECTRUM_COLOR    = "#1f4e79"

# --- Pb K fluorescence region: shade at true energies ---
ax.axvspan(PB_K_ALPHA_TRUE, PB_K_BETA_TRUE,
           alpha=0.30, color='gold', linewidth=0, zorder=0,
           label=r"Pb $K_{\alpha,\beta}$")

# Background-corrected spectrum — step histogram (one step per MCA channel)
ax.step(E, C, where='mid', lw=1.1, color=SPECTRUM_COLOR, zorder=3,
        label=r"$^{137}$Cs")

# --- Theoretical reference lines (dashed) ---
ax.axvline(E_GAMMA, color="forestgreen", lw=1.35, ls="--", alpha=0.85,
           label=f"$E_\\gamma$ = {E_GAMMA:.0f} keV")
ax.axvline(E_CE_TH, color="crimson",     lw=1.35, ls="--", alpha=0.75,
           label=f"$E_{{\\rm CE}}^{{\\rm th}}$ = {E_CE_TH:.0f} keV")
ax.axvline(E_BS_TH, color="darkorange",  lw=1.35, ls="--", alpha=0.75,
           label=f"$E_{{\\rm BS}}^{{\\rm th}}$ = {E_BS_TH:.0f} keV")

# Measured markers (dotted)
ax.axvline(E_edge_meas, color="crimson",    lw=1.15, ls=":", alpha=0.55)
ax.axvline(E_bs_meas,   color="darkorange", lw=1.15, ls=":", alpha=0.55)

# ---------------------------------------------------------------------------
# Annotations  (simplified; details in caption)
# ---------------------------------------------------------------------------

# Photopeak — halfway between original position (0.54) and CE label height (0.96)
ax.text(E_pp_meas - 12, YTOP * 0.77,
        f"Photopeak\n{E_pp_meas:.0f} $\\pm$ {sigma_E_pp:.2f} keV",
        va="top", ha="right", fontsize=ANNOTATION_FS, color="forestgreen")

# Compton edge — near top, left of the CE line (clear of arrow and legend)
ax.text(E_CE_TH - 10, YTOP * 0.96,
        f"Compton edge\n{E_edge_meas:.0f} $\\pm$ {sigma_E_ce:.0f} keV",
        va="top", ha="right", fontsize=ANNOTATION_FS, color="crimson")

# Backscatter — to the right of the backscatter peak
ax.text(E_bs_meas + 10, YTOP * 0.61,
        f"Backscatter\n{E_bs_meas:.0f} $\\pm$ {sigma_E_bs:.1f} keV",
        va="top", ha="left", fontsize=ANNOTATION_FS, color="darkorange")

# Compton continuum arrow — label lower/left with a vertical arrow upward
idx_305   = np.argmin(np.abs(E - 305))
C_loc_305 = np.mean(C[max(0, idx_305-3):idx_305+4])
ax.text(322, C_loc_305 * 0.52, "Compton continuum",
        fontsize=ANNOTATION_FS, color="dimgrey", ha="center")
ax.annotate("",
    xy=(305, C_loc_305),
    xytext=(305, C_loc_305 * 0.66),
    arrowprops=dict(arrowstyle="->", color="dimgrey", lw=1.0))

# ---------------------------------------------------------------------------
# Axes styling
# ---------------------------------------------------------------------------

ax.set_xlim(0, 800)
ax.set_ylim(0, YTOP)
ax.set_xlabel("Energy (keV)", fontsize=AXIS_LABEL_FS)
ax.set_ylabel(r"Counts ($\times 10^4$)", fontsize=AXIS_LABEL_FS)

# Major ticks only: x every 100 keV, y every 10^4
ax.xaxis.set_major_locator(ticker.MultipleLocator(100))
ax.yaxis.set_major_locator(ticker.MultipleLocator(1e4))

# Y-axis: show integers (0,1,2,...) — ×10^4 is in the label
ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, _: f'{int(round(x / 1e4))}'))

# All four spines visible (black border); ticks only on bottom and left
for spine in ax.spines.values():
    spine.set_visible(True)
    spine.set_color('black')
    spine.set_linewidth(1.0)
ax.tick_params(axis='both', which='both', direction='out', top=False, right=False,
               labelsize=TICK_LABEL_FS, width=1.0)

ax.legend(fontsize=LEGEND_FS, framealpha=0.92, loc="upper center",
          bbox_to_anchor=(0.5, -0.28), ncol=3, columnspacing=1.2,
          borderpad=0.8, handlelength=2.0)

fig.subplots_adjust(left=0.11, right=0.985, top=0.95, bottom=0.36)
outpath = FIG_DIR / "fig_cs137.pdf"
plt.savefig(outpath, dpi=200, bbox_inches='tight', pad_inches=0.02)
print(f"Saved → {outpath}")
plt.close()
