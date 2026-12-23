# Gamma-ray spectroscopy with a NaI(Tl) detector

I measured gamma-ray spectra from cesium-137, cobalt-60 and sodium-22, then compared the measured energies with predictions for scattering and absorption. The cesium spectrum below shows how much energy a gamma ray can transfer to an electron in a single Compton scattering event.

[Read the paper](https://davidmcqueston.com/media/science/gamma-ray-spectroscopy/paper.pdf) · [Analysis and peak fits](Module2_Codes/analysis_utils.py) · [Measurements](Module2_Codes/Module2_Data/)

![Background-corrected cesium-137 spectrum with the Compton edge, backscatter peak and photopeak](cs137.png)

I used the 661.657 keV cesium photopeak to calibrate the horizontal axis. After subtracting a background spectrum scaled by detector live time, I located the Compton edge at the steepest part of the smoothed drop. The measured edge was **475.2 ± 20 keV**, consistent with the prediction of about 477 keV. Detector resolution limits the precision. The photopeak itself anchors the calibration, so it is not an independent check.

## Rebuild the figure

Run these commands from the repository root in a Python 3.10+ environment.

```sh
python -m pip install numpy scipy pandas matplotlib
python Module2_Codes/make_figure_1.py
```

The script prints the fitted energies and saves `Module2_Codes/figures/fig_cs137.pdf`. The PNG above was rendered from that PDF. [Analysis parameters](Module2_Codes/analysis_parameters.py) record the background scale factors. The other figure scripts cover the remaining sources and backing measurements. The paper discusses the backscatter offset and systematic uncertainties.

David M. Johnson, Cornell University, PHYS 4400, Spring 2026.
