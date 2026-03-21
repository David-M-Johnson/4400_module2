"""Shared background-subtracted spectrum loading and calibration helpers.

This module centralizes the live-time-based analysis path used in the report:

1. Each source spectrum is corrected channel-by-channel as
   ``N_corr = N_source - alpha * N_background``.
2. The scale factors ``alpha`` are the ratios of source live time to
   background live time extracted from the original MCA ``.Chn`` files.
3. ``Cs_137_new.csv`` is the active bare Cs-137 spectrum throughout.
4. The displayed energy axis is anchored only to the background-corrected
   Cs-137 photopeak, with the report convention ``b = 0``.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import curve_fit

from analysis_parameters import (
    BACKGROUND_CSV,
    BACKGROUND_LIVE_TIME_SCALE_FACTORS,
    CO60_CSV,
    CO60_TA_CSV,
    CS_CSV,
    CS_TA_CSV,
    NA22_CSV,
)


HERE = Path(__file__).parent
DATA_DIR = HERE / "Module2_Data"

CS137_GAMMA_KEV = 661.657
M_E_KEV = 510.999


@dataclass(frozen=True)
class Spectrum:
    """Container for one raw/corrected spectrum."""

    filename: str
    channels: np.ndarray
    raw_counts: np.ndarray
    corrected_counts: np.ndarray
    display_counts: np.ndarray
    background_scale: float

    @property
    def counts(self) -> np.ndarray:
        """Alias for the background-corrected counts used in analysis."""

        return self.corrected_counts


@dataclass(frozen=True)
class Calibration:
    """Linear energy calibration ``E = a C + b`` in keV."""

    slope: float
    intercept: float
    photopeak_channel: float
    photopeak_channel_sigma: float

    def channel_to_energy(self, channel: np.ndarray | float) -> np.ndarray | float:
        return self.slope * channel + self.intercept


def gauss_bg(
    x: np.ndarray,
    amp: float,
    mu: float,
    sig: float,
    bg0: float,
    bg1: float,
) -> np.ndarray:
    """Gaussian peak plus local linear background."""

    return amp * np.exp(-0.5 * ((x - mu) / sig) ** 2) + bg0 + bg1 * x


def fit_gauss_bg(
    channels: np.ndarray,
    counts: np.ndarray,
    fit_slice: slice,
    p0: list[float],
) -> tuple[np.ndarray, np.ndarray]:
    """Fit a Gaussian plus local linear background in one channel window."""

    x = channels[fit_slice].astype(float)
    y = counts[fit_slice].astype(float)
    return curve_fit(gauss_bg, x, y, p0=p0, maxfev=50000)


def load_csv(filename: str) -> tuple[np.ndarray, np.ndarray]:
    """Load channel and counts from one CSV file."""

    df = pd.read_csv(DATA_DIR / filename)
    return (
        df["channel"].to_numpy(dtype=float),
        df["counts"].to_numpy(dtype=float),
    )


def background_alpha_for(filename: str) -> float:
    """Return the live-time-based background scale factor for one source."""

    try:
        return BACKGROUND_LIVE_TIME_SCALE_FACTORS[filename]
    except KeyError as exc:
        raise KeyError(f"No background scale factor configured for {filename}") from exc


def load_spectrum(filename: str) -> Spectrum:
    """Load one spectrum and apply live-time-based background subtraction.

    The correction is applied to raw channel counts before any fitting,
    normalization, or smoothing:

        N_corr(C) = N_source(C) - alpha * N_background(C)

    Negative bins can occur after subtraction in low-statistics regions; those
    are clipped only for plotting and area-normalization convenience.
    """

    channels, raw_counts = load_csv(filename)
    if filename == BACKGROUND_CSV:
        return Spectrum(
            filename=filename,
            channels=channels,
            raw_counts=raw_counts,
            corrected_counts=raw_counts.copy(),
            display_counts=raw_counts.copy(),
            background_scale=0.0,
        )

    bg_channels, bg_counts = load_csv(BACKGROUND_CSV)
    if not np.array_equal(channels, bg_channels):
        raise ValueError(
            f"Channel grid mismatch between {filename} and {BACKGROUND_CSV}"
        )

    scale = background_alpha_for(filename)
    corrected_counts = raw_counts - scale * bg_counts
    return Spectrum(
        filename=filename,
        channels=channels,
        raw_counts=raw_counts,
        corrected_counts=corrected_counts,
        display_counts=np.clip(corrected_counts, 0.0, None),
        background_scale=scale,
    )


def display_calibration() -> Calibration:
    """Return the report's displayed calibration.

    The background-corrected photopeak centroid from ``Cs_137_new.csv`` is
    anchored to the NNDC value of 661.657 keV while retaining the report
    convention ``b = 0``.
    """

    spectrum = load_spectrum(CS_CSV)
    popt_pp, pcov_pp = fit_gauss_bg(
        spectrum.channels,
        spectrum.corrected_counts,
        slice(230, 280),
        p0=[40000, 252, 8, 1000, 0],
    )

    photopeak_channel = float(popt_pp[1])
    slope = CS137_GAMMA_KEV / photopeak_channel
    return Calibration(
        slope=float(slope),
        intercept=0.0,
        photopeak_channel=photopeak_channel,
        photopeak_channel_sigma=float(np.sqrt(pcov_pp[1, 1])),
    )


def backscatter_crosscheck_calibration() -> Calibration:
    """Optional Cs-137 photopeak/backscatter calibration diagnostic."""

    spectrum = load_spectrum(CS_CSV)
    channels = spectrum.channels
    counts = spectrum.corrected_counts

    popt_ph, pcov_ph = curve_fit(
        gauss_bg,
        channels[230:280],
        counts[230:280],
        p0=[45000, 253, 8, 500, 0],
        maxfev=20000,
    )
    popt_bs, _ = curve_fit(
        gauss_bg,
        channels[55:105],
        counts[55:105],
        p0=[8000, 78, 12, 20000, 50],
        maxfev=20000,
    )

    backscatter_kev = CS137_GAMMA_KEV / (1 + 2 * CS137_GAMMA_KEV / M_E_KEV)
    slope = (CS137_GAMMA_KEV - backscatter_kev) / (popt_ph[1] - popt_bs[1])
    intercept = CS137_GAMMA_KEV - slope * popt_ph[1]

    return Calibration(
        slope=float(slope),
        intercept=float(intercept),
        photopeak_channel=float(popt_ph[1]),
        photopeak_channel_sigma=float(np.sqrt(pcov_ph[1, 1])),
    )
