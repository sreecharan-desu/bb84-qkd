"""Validation, determinism and integration tests for bb84_core and demo."""

import random

import numpy as np
import pytest

from bb84_core import BB84SentinelProtocol, EveAttacker, prepare, session_qber
from demo import run_session

IDEAL = dict(p_depol=0, p_burst=0, drift_amp=0, jitter=0)


def test_prepare_rejects_bad_input():
    with pytest.raises(ValueError):
        prepare(2, 0)
    with pytest.raises(ValueError):
        prepare(0, 5)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"n_bits": 0},
        {"p_depol": 1.5},
        {"p_sentinel": -0.1},
        {"drift_period": 0},
        {"burst_len": -1},
    ],
)
def test_protocol_rejects_bad_config(kwargs):
    with pytest.raises(ValueError):
        BB84SentinelProtocol(**kwargs)


def test_eve_rejects_negative_probability():
    with pytest.raises(ValueError):
        EveAttacker(-0.2)


def test_same_seed_is_reproducible():
    a = session_qber(0.3, n=1000, rng=random.Random(11))
    b = session_qber(0.3, n=1000, rng=random.Random(11))
    assert a == b


def test_noiseless_no_eve_has_zero_errors():
    assert session_qber(None, n=2000, rng=random.Random(5), **IDEAL) == 0.0


def test_sift_splits_sentinel_and_key_bits():
    pr = BB84SentinelProtocol(n_bits=500, p_sentinel=0.3, rng=random.Random(6), **IDEAL)
    key, sent = pr.simulate_session()
    matched = len(key) + len(sent)
    assert 0 < len(sent) < matched
    assert matched < 500  # about half are discarded for basis mismatch


def test_smart_eve_still_bounded():
    eve = EveAttacker(0.5, smart=True, rng=random.Random(8))
    pr = BB84SentinelProtocol(n_bits=3000, rng=random.Random(9), **IDEAL)
    key, sent = pr.simulate_session(eve)
    assert 0.0 < np.mean(key + sent) < 0.5


def test_demo_session_shows_eve_raises_qber():
    quiet = run_session(4000, None, seed=1)
    attacked = run_session(4000, 0.8, seed=1)
    assert attacked["total"] > quiet["total"] + 0.05
