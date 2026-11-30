"""Corrected BB84 polarization model used by tests and the notebook study."""

from __future__ import annotations

import math
import random

import numpy as np

# Basis 0 (+): 0 and pi/2. Basis 1 (x): pi/4 and 3pi/4.
BASIS_ANGLE = {0: 0.0, 1: np.pi / 4}


def prepare(bit: int, basis: int) -> float:
    """Polarization angle for Alice's bit in her basis."""
    return BASIS_ANGLE[basis] + (np.pi / 2) * bit


def measure(phi: float, basis: int, rng: random.Random) -> int:
    """Projective measurement. P(bit 0) = cos^2(phi - basis angle)."""
    p0 = math.cos(phi - BASIS_ANGLE[basis]) ** 2
    return 0 if rng.random() < p0 else 1


class BB84SentinelProtocol:
    """BB84 over a noisy fiber, with a random fraction of qubits as sentinels."""

    def __init__(
        self,
        n_bits: int = 1000,
        p_sentinel: float = 0.20,
        p_depol: float = 0.03,
        p_burst: float = 0.01,
        burst_len: int = 10,
        p_burst_depol: float = 0.5,
        drift_amp: float = 0.10,
        drift_period: float = 400,
        jitter: float = 0.02,
        rng: random.Random | None = None,
    ):
        self.rng = rng or random.Random()
        self.n_bits = n_bits
        self.p_depol = p_depol
        self.p_burst = p_burst
        self.burst_len = burst_len
        self.p_burst_depol = p_burst_depol
        self.drift_amp = drift_amp
        self.drift_period = drift_period
        self.jitter = jitter
        r = self.rng
        self.alice_bits = np.array([r.randint(0, 1) for _ in range(n_bits)])
        self.alice_bases = np.array([r.randint(0, 1) for _ in range(n_bits)])
        self.sentinel_mask = np.array([r.random() < p_sentinel for _ in range(n_bits)])
        self.phase = r.random() * 2 * np.pi

    def drift(self, t: int) -> float:
        return (
            self.drift_amp * math.sin(2 * np.pi * t / self.drift_period + self.phase)
            + self.rng.gauss(0, self.jitter)
        )

    def simulate_session(self, eve=None):
        r = self.rng
        bob_bases = np.array([r.randint(0, 1) for _ in range(self.n_bits)])
        bob_results = np.zeros(self.n_bits, dtype=int)
        burst_left = 0
        for i in range(self.n_bits):
            phi = prepare(self.alice_bits[i], self.alice_bases[i])
            if eve is not None:
                phi = eve.attack(phi, i)
            phi += self.drift(i)
            if burst_left > 0:
                p = self.p_burst_depol
                burst_left -= 1
            else:
                p = self.p_depol
                if r.random() < self.p_burst:
                    burst_left = self.burst_len
            if r.random() < p:
                phi = r.random() * np.pi
            bob_results[i] = measure(phi, bob_bases[i], r)
        return self.sift(bob_results, bob_bases)

    def sift(self, bob_results, bob_bases):
        k_err, s_err = [], []
        for i in range(self.n_bits):
            if self.alice_bases[i] == bob_bases[i]:
                err = int(self.alice_bits[i] != bob_results[i])
                (s_err if self.sentinel_mask[i] else k_err).append(err)
        return k_err, s_err


class EveAttacker:
    """Blind intercept-resend. Eve cannot see which qubits are sentinels."""

    def __init__(
        self,
        p_intercept: float = 0.20,
        smart: bool = False,
        rng: random.Random | None = None,
    ):
        self.p = p_intercept
        self.smart = smart
        self.rng = rng or random.Random()

    def attack(self, phi: float, t: int) -> float:
        p = self.p
        if self.smart:
            p = self.p * (4.0 if (t % 50) < 10 else 0.25)
        if self.rng.random() < min(p, 1.0):
            b = self.rng.randint(0, 1)
            bit = measure(phi, b, self.rng)
            return prepare(bit, b)
        return phi


def session_qber(eve_p, n=5000, rng=None, **kw):
    rng = rng or random.Random(0)
    pr = BB84SentinelProtocol(n_bits=n, rng=random.Random(rng.random()), **kw)
    eve = EveAttacker(eve_p, rng=random.Random(rng.random())) if eve_p is not None else None
    k, s = pr.simulate_session(eve)
    return float(np.mean(k + s))
