# Within-athlete z-score alert rules

Reference implementation of selected PINGO v5.6 calculations and a reconstructed simulation of the Brunel Mood Scale (BRUMS) pathway. Version 0.1.0 of the research software and the archived results are available from [Zenodo](https://doi.org/10.5281/zenodo.24699569).

The simulation uses synthetic trajectories to examine how individual reference length, score distributions, serial correlation and drift affect alert frequencies. It compares a cumulative reference and a rolling 20-session reference on the same trajectories. It covers selected mathematical rules in a research implementation. The results do not establish efficacy in athletes or equivalence to a production application.

## Reproducing the archived outputs

The original environment used Python 3.13.5. Install the pinned dependencies and run from a working copy:

```sh
python -m pip install -r requirements.txt
python code/simulate.py --rho-index 0
python code/simulate.py --rho-index 1
python code/simulate.py --rho-index 2
python code/compare.py
```

Each run writes files under `results/`. The archived runs used 20,000 trajectories per condition and 80 sessions. The simulation and comparison scripts, pinned environment, synthetic simulation tables, run manifests, logs and license texts in this repository match their counterparts in the Zenodo release. This repository supplies a shorter README, citation metadata and checksums for the repository files. Consult the archived README for the full simulation assumptions and the provenance of the manuscript comparisons.

## Citation and licenses

Cite the software release using [CITATION.cff](CITATION.cff) or its [version DOI](https://doi.org/10.5281/zenodo.24699569). The code and requirements are available under the [MIT License](LICENSES/MIT.txt). The documentation and simulation results are available under [CC BY 4.0](LICENSES/CC-BY-4.0.txt).
