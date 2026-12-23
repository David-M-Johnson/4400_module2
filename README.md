# Gamma-ray spectroscopy with a NaI(Tl) detector

The most prominent peak in the cesium-137 spectrum below is at 661.657 keV. That’s the energy of the gamma ray I was measuring. So why did I also measure so many events at lower energies?

One possibility is that the gamma ray scatters off an electron in the detector and then escapes. In that case, the detector measures the energy the gamma ray gave the electron. The most energy it can give up in a single collision is about 477 keV, when it scatters straight back. This gives rise to the drop in the spectrum called the *Compton edge*.

![Background-corrected cesium-137 spectrum with the Compton edge, backscatter peak and photopeak](cs137.png)

I used the 661.657 keV peak to calibrate the energy axis. I scaled the background measurement by the detector live time, subtracted it, and found the steepest part of the drop in the smoothed spectrum. I measured the edge at **475.2 ± 20 keV**. Since I’d used the peak to set the energy scale, it was the position of the edge that gave me an independent check on the scattering calculation.

I also measured the spectra of cobalt-60 and sodium-22. The [paper](https://davidmcqueston.com/media/science/gamma-ray-spectroscopy/paper.pdf) includes the other spectra, the uncertainty calculation and a discussion of the backscatter peak.

[Analysis and peak fits](Module2_Codes/analysis_utils.py) · [Measurements](Module2_Codes/Module2_Data/)

## Rebuild the figure

Run these commands from the repository root in a Python 3.10+ environment.

```sh
python -m pip install numpy scipy pandas matplotlib
python Module2_Codes/make_figure_1.py
```

The script prints the fitted energies and saves `Module2_Codes/figures/fig_cs137.pdf`. The PNG above was rendered from that PDF. [Analysis parameters](Module2_Codes/analysis_parameters.py) record the background scale factors. The other figure scripts cover the remaining sources and backing measurements.

David M. Johnson, Cornell University, PHYS 4400, Spring 2026.
