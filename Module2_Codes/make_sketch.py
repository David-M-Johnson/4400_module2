"""
make_sketch.py  (v6 — designer polish)
----------------------------------------
Minimal visual refinements:
  - Richer, more harmonious color palette
  - Scintillation label italic, slightly darker and larger
  - Box label font slightly larger and medium weight
  - Vertex dots slightly larger for better visibility
  - Panel (b) boxes slightly warmer/more saturated background
  - Arrow color in (a) unified to dark charcoal
  - Source label font matched to box label style
  - Figure background white (explicit)
"""

from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
from plot_style import use_computer_modern
use_computer_modern()
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

HERE    = Path(__file__).parent
FIG_DIR = HERE / "figures"
FIG_DIR.mkdir(exist_ok=True)

fig = plt.figure(figsize=(3.375, 3.0), facecolor='white')

# ══════════════════════════════════════════════════════
# TOP PANEL: apparatus chain
# ══════════════════════════════════════════════════════
ax1 = fig.add_axes([0.05, 0.56, 0.92, 0.39])
ax1.set_xlim(0, 10)
ax1.set_ylim(0, 1.8)
ax1.axis('off')
ax1.set_facecolor('white')

ax1.text(0.01, 0.98, "(a)", transform=ax1.transAxes,
         ha='left', va='top', fontsize=10.0, fontweight='bold', color='#1a1a2e')

def box(ax, x, y, w, h, label, fc='#ddeeff', ec='steelblue'):
    r = mpatches.FancyBboxPatch((x, y), w, h,
        boxstyle="round,pad=0.07", facecolor=fc, edgecolor=ec, lw=0.75)
    ax.add_patch(r)
    ax.text(x + w/2, y + h/2, label,
            ha='center', va='center', fontsize=8.0, fontweight='medium', color='#1a1a2e')

# Arrow color unified to soft charcoal
ARROW_COL = '#333333'
def arr(ax, x1, x2, y=1.0, col=ARROW_COL):
    ax.annotate('', xy=(x2, y), xytext=(x1, y),
        arrowprops=dict(arrowstyle='->', color=col, lw=1.0))

# Source icon
ax1.plot(0.45, 1.0, 'o', ms=11, color='#FFB300',
         markeredgecolor='#E65100', markeredgewidth=1.0, zorder=4)
ax1.text(0.45, 0.82, 'source',
         ha='center', va='top', fontsize=7.5, color='#E65100', fontweight='medium')

# γ on incoming arrow — orange to match source
arr(ax1, 0.72, 1.90)
ax1.text(1.30, 1.17, r'$\gamma$', ha='center', fontsize=9.0, color='#E65100')

# NaI(Tl) crystal — richer blue
box(ax1, 1.90, 0.42, 1.50, 1.16, 'NaI(Tl)\ncrystal',
    fc='#C8E6FA', ec='#2196F3')

# Scintillation arrow + label — italic, slightly more visible
arr(ax1, 3.40, 5.90)
ax1.text(4.65, 1.17, 'scintillation',
         ha='center', fontsize=7.0, color='#666666', style='italic')

# PMT — warmer yellow
box(ax1, 5.90, 0.55, 1.05, 0.90, 'PMT',
    fc='#FFF8E1', ec='#F9A825')
arr(ax1, 6.95, 7.20)

# Amp
box(ax1, 7.20, 0.55, 1.05, 0.90, 'Amp',
    fc='#F5F5F5', ec='#9E9E9E')
arr(ax1, 8.25, 8.50)

# MCA
box(ax1, 8.50, 0.55, 1.05, 0.90, 'MCA',
    fc='#F5F5F5', ec='#9E9E9E')

# ══════════════════════════════════════════════════════
# BOTTOM PANEL: three interaction processes
# ══════════════════════════════════════════════════════
ax2 = fig.add_axes([0.06, 0.02, 0.93, 0.54])
ax2.set_xlim(0, 10)
ax2.set_ylim(0, 3.0)
ax2.axis('off')
ax2.set_facecolor('white')

ax2.text(0.01, 1.02, "(b)", transform=ax2.transAxes,
         ha='left', va='top', fontsize=10.0, fontweight='bold', color='#1a1a2e')

# Panel (b) boxes — slightly warmer background, cleaner border
for cx in [1.85, 5.05, 8.25]:
    r = mpatches.FancyBboxPatch((cx - 1.30, 0.20), 2.60, 2.40,
        boxstyle="round,pad=0.08", facecolor='#EEF6FF',
        edgecolor='#90CAF9', lw=0.8, alpha=0.9)
    ax2.add_patch(r)

ARROW = dict(arrowstyle='->', lw=1.0)

# ---- (i) Photoelectric Effect ---------------------------------------------
C_GRN = '#1B5E20'   # deep green
vx1, vy1 = 1.85, 1.75
ax2.annotate('', xy=(vx1, vy1), xytext=(0.85, vy1),
    arrowprops=dict(**ARROW, color=C_GRN))
ax2.text(1.33, vy1 + 0.20, r'$\gamma$', fontsize=9.0, ha='center', color=C_GRN)
ax2.plot(vx1, vy1, 'o', ms=4.5, color=C_GRN, zorder=5)
ax2.annotate('', xy=(2.82, vy1), xytext=(vx1, vy1),
    arrowprops=dict(**ARROW, color=C_GRN))
ax2.plot(2.82, vy1, 'x', ms=6, color=C_GRN, mew=1.3)
ax2.text(2.34, vy1 - 0.34, r'$e^-$', fontsize=8.0, ha='center', color=C_GRN)

ax2.text(1.85, 0.35, '(i) Photoelectric\nEffect',
         ha='center', va='bottom', fontsize=7.6, fontweight='medium', color=C_GRN, style='italic')

# ---- (ii) Compton Scattering ----------------------------------------------
C_NVY = '#0D1B6E'       # deep navy
C_CBL = '#5C7CFA'       # cornflower
vx2, vy2 = 4.70, 1.75
ax2.annotate('', xy=(vx2, vy2), xytext=(3.90, vy2),
    arrowprops=dict(**ARROW, color=C_NVY))
ax2.text(4.27, vy2 + 0.20, r'$\gamma$', fontsize=9.0, ha='center', color=C_NVY)
ax2.plot(vx2, vy2, 'o', ms=4.5, color=C_NVY, zorder=5)
ax2.annotate('', xy=(5.65, 2.28), xytext=(vx2, vy2),
    arrowprops=dict(**ARROW, color=C_CBL))
ax2.text(5.68, 2.34, r"$\gamma'$", fontsize=8.0, ha='center', color=C_CBL)
ax2.annotate('', xy=(5.55, 1.18), xytext=(vx2, vy2),
    arrowprops=dict(**ARROW, color=C_NVY))
ax2.text(5.60, 1.00, r'$e^-$', fontsize=8.0, ha='center', color=C_NVY)

ax2.text(5.05, 0.35, '(ii) Compton\nScattering',
         ha='center', va='bottom', fontsize=7.6, fontweight='medium', color=C_NVY, style='italic')

# ---- (iii) Pair Production ------------------------------------------------
C_DRD = '#7B1A1A'   # deep red
C_CRM = '#C0392B'   # crimson
vx3, vy3 = 7.68, 1.75
ax2.annotate('', xy=(vx3, vy3), xytext=(7.10, vy3),
    arrowprops=dict(**ARROW, color=C_DRD))
ax2.text(7.37, vy3 + 0.20, r'$\gamma$', fontsize=9.0, ha='center', color=C_DRD)
ax2.plot(vx3, vy3, 'o', ms=4.5, color=C_DRD, zorder=5)

sx3u, sy3u = 8.35, 2.18
ax2.annotate('', xy=(sx3u, sy3u), xytext=(vx3, vy3),
    arrowprops=dict(**ARROW, color=C_DRD))
ax2.text((vx3+sx3u)/2 - 0.18, (vy3+sy3u)/2 + 0.13,
         r'$e^+$', fontsize=7.5, ha='center', color=C_DRD)
ax2.plot(sx3u, sy3u, 'o', ms=3.5, color=C_CRM, zorder=5)

ep_len = np.sqrt((sx3u - vx3)**2 + (sy3u - vy3)**2)
em_dir = np.array([0.92, -0.47])
em_dir /= np.linalg.norm(em_dir)
em_end = np.array([vx3, vy3]) + ep_len * 0.93 * em_dir
em_arrow_end = np.array([vx3, vy3]) + ep_len * 0.93 * 0.85 * em_dir
em_arrow_target = em_arrow_end + 0.09 * em_dir
ax2.annotate('', xy=tuple(em_arrow_target), xytext=(vx3, vy3),
    arrowprops=dict(**ARROW, color=C_DRD))
ax2.text((vx3+em_end[0])/2 - 0.18, (vy3+em_end[1])/2 - 0.15,
         r'$e^-$', fontsize=7.5, ha='center', color=C_DRD)
ax2.plot(em_end[0], em_end[1], '+', ms=8, color=C_DRD, mew=1.3, zorder=6)

ax2.annotate('', xy=(9.20, 2.44), xytext=(sx3u, sy3u),
    arrowprops=dict(**ARROW, color=C_CRM))
gamma_pair_x = 9.24
ax2.text(gamma_pair_x, 2.40, r'$\gamma$', fontsize=8.0, ha='center', color=C_CRM)
ax2.annotate('', xy=(9.20, 1.92), xytext=(sx3u, sy3u),
    arrowprops=dict(**ARROW, color=C_CRM))
ax2.text(gamma_pair_x, 1.84, r'$\gamma$', fontsize=8.0, ha='center', color=C_CRM)

ax2.text(8.25, 0.35, '(iii) Pair\nProduction',
         ha='center', va='bottom', fontsize=7.6, fontweight='medium', color=C_DRD, style='italic')

outpath = FIG_DIR / "fig_sketch.pdf"
plt.savefig(outpath, dpi=200, bbox_inches='tight', facecolor='white')
print(f"Saved -> {outpath}")
plt.close()
