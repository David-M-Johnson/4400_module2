# Gamma-ray energy deposition in NaI(Tl)

[Report](https://davidmcqueston.com/media/science/gamma-ray-spectroscopy/paper.pdf) · [Report source](PHYS4400M2_Draft.tex) · [Analysis and peak fits](Module2_Codes/analysis_utils.py) · [Measurements](Module2_Codes/Module2_Data/)

A NaI(Tl) scintillation detector produces an output pulse proportional to the total energy deposited in its crystal, making it a direct spectrometer of gamma-ray interactions. I measured background-corrected gamma-ray spectra from cesium-137, cobalt-60 and sodium-22 to compare spectral features with kinematic predictions for photoelectric absorption, Compton scattering and pair production.

The NaI(Tl) pulse height records total deposited energy. Full deposition produces a photopeak, partial Compton escape fills the continuum below a kinematic edge, and a backscatter peak arises from photons scattered back into the detector from outside.

![Background-corrected cesium-137 spectrum with the Compton edge, backscatter peak and photopeak](cs137.png)

## Methods

I applied live-time-scaled background subtraction to each source run, with live times extracted from the original MCA `.Chn` files. I anchored the energy calibration to the background-corrected cesium-137 photopeak at 661.657 keV and retained a zero intercept:

```text
Energy (keV) = 2.61095 × channel
```

Peak centroids came from Gaussian fits with a local linear background. I located the Compton edge from the minimum of the first derivative after Gaussian smoothing. The Compton edge and backscatter peak then provided calibration checks rather than anchors.

## Results

| Spectral feature | Measured energy | Reference energy |
| --- | ---: | ---: |
| Cesium-137 Compton edge | 475.2 ± 20 keV | 477.3 keV |
| Cesium-137 backscatter peak | 204.9 keV | 184.3 keV |
| Cobalt-60 photopeaks | 1168.8 ± 1.5 and 1328.1 ± 3.5 keV | 1173.2 and 1332.5 keV |
| Sodium-22 annihilation peak | 516.7 ± 0.4 keV | 511.0 keV |
| Sodium-22 higher-energy photopeak | 1272.1 ± 1.8 keV | 1274.5 keV |

The Compton edge lies within 2.1 keV (0.4%) of the kinematic prediction, and both cobalt-60 photopeaks fall within 4.4 keV of the reference values. Neither predicted cobalt-60 escape peak is resolved above the Compton background.

The primary limitations are the zero-intercept calibration and the low-energy sensitivity to scaled background subtraction. The backscatter peak falls 20.6 keV above the kinematic value. This residual is consistent with a 29.9 keV ADC threshold offset omitted by the zero-intercept calibration. The sodium-22 annihilation offset provides an independent cross-check of the same systematic.

With tantalum backing, the background-corrected low-energy spectrum remains within about 10% of the unbacked spectrum over 40–100 keV after normalization to equal photopeak area. No isolated tantalum fluorescence peak is resolved.

The ±20 keV Compton-edge uncertainty is a conservative estimate of the resolution systematic. The other quoted uncertainties come from the peak fits. The [report](PHYS4400M2_Draft.tex) gives the uncertainty analysis and reference sources.

## Rebuild the figure

Run these commands from the repository root in a Python 3.10+ environment.

```sh
python -m pip install numpy scipy pandas matplotlib
python Module2_Codes/make_figure_1.py
```

The script prints the fitted energies and saves `Module2_Codes/figures/fig_cs137.pdf`. The PNG above was rendered from that PDF. [Analysis parameters](Module2_Codes/analysis_parameters.py) record the background scale factors. The other figure scripts cover the remaining sources and backing measurements.

David M. Johnson, Cornell University.
