"""Sanity checks for the corrected BB84 polarization model."""

import random

import numpy as np

from bb84_core import EveAttacker, BB84SentinelProtocol, measure, prepare, session_qber


def test_wrong_basis_is_fifty_fifty():
    rng = random.Random(1)
    samples = [measure(prepare(0, 0), 1, rng) for _ in range(20000)]
    assert abs(np.mean(samples) - 0.5) < 0.02


def test_right_basis_is_deterministic_without_noise():
    rng = random.Random(2)
    # bit 0 in basis 1, measured in basis 1 → always 0
    samples = [measure(prepare(0, 1), 1, rng) for _ in range(5000)]
    assert np.mean(samples) == 0.0


def test_noiseless_intercept_resend_qber_matches_theory():
    ideal = dict(p_depol=0, p_burst=0, drift_amp=0, jitter=0)
    rng = random.Random(3)
    for p in (0.2, 0.5, 1.0):
        q = session_qber(p, n=8000, rng=rng, **ideal)
        expected = 0.25 * p
        assert abs(q - expected) < 0.03, f"p={p}: got {q}, expected ~{expected}"


def test_noise_only_qber_under_abort_threshold():
    rng = random.Random(4)
    qs = [session_qber(None, n=4000, rng=rng) for _ in range(3)]
    assert np.mean(qs) < 0.11
