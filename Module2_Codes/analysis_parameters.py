"""Shared analysis parameters for Module 2.

The background-subtraction scale factors below are fixed analysis inputs. Each
alpha is the source live time divided by the background live time, extracted
from the original MCA ``.Chn`` files:

    N_corr(C) = N_source(C) - alpha * N_background(C)

These values are kept in one module so every figure and downstream analysis
uses the same live-time normalization.
"""

CS_CSV = "Cs_137_new.csv"
CS_TA_CSV = "cs_137_Ta_Backing_03112026.csv"
CO60_CSV = "Co_60_03112026.csv"
CO60_TA_CSV = "Co_60_Ta_Backing_03122026.csv"
NA22_CSV = "Na_22_03122026.csv"
BACKGROUND_CSV = "background.csv"

BACKGROUND_LIVE_TIME_SCALE_FACTORS = {
    CO60_CSV: 2.87272558,
    CO60_TA_CSV: 1.95837483,
    NA22_CSV: 2.34142224,
    CS_CSV: 0.64788504,
    CS_TA_CSV: 0.39365364,
}
