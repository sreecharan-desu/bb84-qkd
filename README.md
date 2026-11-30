# bb84-qkd

[![CI](https://github.com/sreecharan-desu/bb84-qkd/actions/workflows/ci.yml/badge.svg)](https://github.com/sreecharan-desu/bb84-qkd/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

BB84 with sentinel qubits: a negative-result study.

> [!IMPORTANT]
> an earlier version of this repo claimed that sentinel qubits plus a classifier (aece) catch sub-threshold eavesdroppers and recover up to 25% more secure key. **those claims were wrong.** they came from bugs in the simulator. with the physics fixed, the idea does not hold up. this readme describes the corrected study.

I tested whether mixing sentinel qubits into BB84 and training a random forest (AECE) on sentinel-vs-key error stats could catch a blind eavesdropper under the usual ~11% QBER abort. With a corrected polarization model, sentinels add nothing beyond the overall error rate, and the extra abort rule never raises the secure key rate.

![delta qber per session](https://github.com/sreecharan-desu/bb84-qkd/raw/main/plots/fingerprint_analysis.png)

## Run locally

```bash
pip install -r requirements.txt
jupyter notebook notebook/bb84.ipynb   # regenerates plots/
python demo.py
```

Corrected paper: [paper/bb84_corrected_paper.pdf](paper/bb84_corrected_paper.pdf). Original course reports in `docs/` are superseded — see [docs/CORRECTION.md](docs/CORRECTION.md).

## Stack

Python 3.9+ · numpy · scikit-learn · matplotlib · jupyter

## Tests

```bash
pip install -r requirements.txt
pytest -q
```

Sanity checks: wrong-basis measurement ~50/50, noiseless intercept-resend QBER ≈ 25%·p, noise-only QBER under the abort threshold. CI also executes the notebooks headless with nbconvert.

## License

MIT — see [LICENSE](LICENSE).

Institution: IIIT Andhra Pradesh · Author: Sree Charan Desu
