"""Shared Matplotlib styling for manuscript figures."""

import matplotlib as mpl


def use_computer_modern() -> None:
    """Apply a Computer Modern text stack across figure text and math."""
    mpl.rcParams.update({
        "font.family": "serif",
        "font.serif": ["cmr10"],
        "mathtext.fontset": "cm",
        "axes.formatter.use_mathtext": True,
        "axes.unicode_minus": False,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
    })
