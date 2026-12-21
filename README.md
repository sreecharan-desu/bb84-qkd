# bb84-qkd

[![CI](https://github.com/sreecharan-desu/bb84-qkd/actions/workflows/ci.yml/badge.svg)](https://github.com/sreecharan-desu/bb84-qkd/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

BB84 with sentinel qubits: a negative-result study.

> [!IMPORTANT]
> an earlier version of this repo claimed that sentinel qubits plus a classifier (aece) catch sub-threshold eavesdroppers and recover up to 25% more secure key. **those claims were wrong.** they came from bugs in the simulator. with the physics fixed, the idea does not hold up. this readme describes the corrected study.

I tested whether mixing sentinel qubits into BB84 and training a random forest (AECE) on sentinel-vs-key error stats could catch a blind eavesdropper under the usual ~11% QBER abort. With a corrected polarization model, sentinels add nothing beyond the overall error rate, and the extra abort rule never raises the secure key rate.

![delta qber per session](https://github.com/sreecharan-desu/bb84-qkd/raw/main/plots/fingerprint_analysis.png)

## Layout

| Path | Purpose |
|---|---|
| `bb84_core.py` | Polarization model: `prepare`, `measure`, `BB84SentinelProtocol` (noisy fiber with depolarization, bursts, drift, sentinel mask), `EveAttacker` (blind intercept-resend), `session_qber` |
| `demo.py` | CLI comparing a noise-only session with a blind-eavesdropper session |
| `notebook/` | Study notebooks; `bb84.ipynb` regenerates the figures in `plots/` |
| `tests/` | pytest suite (pure Python, seeded, offline) |
| `paper/`, `docs/` | Corrected paper; superseded course reports |

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
```

## Usage

```bash
python demo.py                      # defaults: 4000 qubits, Eve intercepts 50%
python demo.py --p-intercept 0.2 --seed 1
jupyter notebook notebook/bb84.ipynb
```

```python
import random
from bb84_core import session_qber

session_qber(None, n=5000, rng=random.Random(0))  # noise only
session_qber(0.5, n=5000, rng=random.Random(0))  # blind Eve, 50% intercept
```

Invalid parameters (probabilities outside [0, 1], `n_bits < 1`, bad bit/basis) raise `ValueError`.

## Tests and checks

```bash
pytest -q
ruff check . && ruff format --check .
mypy bb84_core.py demo.py
```

Tests cover wrong-basis measurement (~50/50), noiseless intercept-resend QBER (about 25% x intercept rate), noise-only QBER under the 11% abort threshold, input validation and seeded reproducibility. CI (`.github/workflows/ci.yml`) runs lint, typecheck, pytest and headless execution of the notebooks.

## Deployment

This is a research codebase, not a service; there is nothing to deploy. Results are reproducible by running the notebooks with the pinned seeds.

## License

MIT — see [LICENSE](LICENSE).

Institution: IIIT Andhra Pradesh · Author: Sree Charan Desu
