"""Demo: a blind intercept-resend eavesdropper vs. sentinel and key error rates.

Uses the corrected polarization model in bb84_core.py. Run: python demo.py
"""

from __future__ import annotations

import argparse
import random

import numpy as np

from bb84_core import BB84SentinelProtocol, EveAttacker

QBER_LIMIT = 0.11
DELTA_THRESHOLD = 0.02


def run_session(n_bits: int, p_intercept: float | None, seed: int) -> dict[str, float]:
    rng = random.Random(seed)
    protocol = BB84SentinelProtocol(n_bits=n_bits, rng=rng)
    eve = EveAttacker(p_intercept, rng=rng) if p_intercept is not None else None
    key_err, sent_err = protocol.simulate_session(eve)
    total = float(np.mean(key_err + sent_err))
    s = float(np.mean(sent_err)) if sent_err else float("nan")
    k = float(np.mean(key_err)) if key_err else float("nan")
    return {"sentinel": s, "key": k, "total": total, "delta": k - s}


def report(title: str, r: dict[str, float]) -> None:
    print(title)
    print(f"  sentinel error rate : {r['sentinel']:.2%}")
    print(f"  key error rate      : {r['key']:.2%}")
    print(f"  overall QBER        : {r['total']:.2%}  (abort above {QBER_LIMIT:.0%})")
    print(f"  delta (key - sent.) : {r['delta']:+.2%}")
    print(f"  delta flag          : {'yes' if abs(r['delta']) > DELTA_THRESHOLD else 'no'}")
    print(f"  QBER abort          : {'yes' if r['total'] > QBER_LIMIT else 'no'}\n")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--n-bits", type=int, default=4000)
    ap.add_argument("--p-intercept", type=float, default=0.5)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()

    report("No eavesdropper (channel noise only)", run_session(args.n_bits, None, args.seed))
    report(
        f"Blind eavesdropper intercepting {args.p_intercept:.0%} of qubits",
        run_session(args.n_bits, args.p_intercept, args.seed),
    )
    print("A blind Eve cannot tell sentinels from key qubits, so both error rates rise")
    print("together. The delta carries no information beyond the overall QBER.")


if __name__ == "__main__":
    main()
