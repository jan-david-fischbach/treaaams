"""Tests for the ``direction`` keyword of ``sw.periodic_to_pw`` and ``cw.periodic_to_pw``."""

import numpy as np
import pytest

from treaaams import cw, sw

EPS = 1e-9


def _treams_sign(q):
    q = np.asarray(q)
    return np.where((q.imag > 0) | ((q.imag == 0) & (q.real >= 0)), 1, -1)


SW_ARGS = [  # kx, ky, kz, pol, l, m, qol, area
    (1, 2, 3 + 4j, 0, 5, -4, 0, 2),
    (1, 2, -3 + 0.5j, 1, 3, 2, 1, 2),
    (0.3, -0.2, -2.0, 1, 4, 1, 1, 1.5),
    (0.3, -0.2, 2.0, 0, 2, 0, 0, 1.5),
]

CW_ARGS = [  # kx, ky, kz, pol, qz, m, qol, area
    (6, -5, 4, 1, 4, 3, 1, 2),
    (0.3, -0.5, 0, 0, 0, 1, 0, 2.0),
    (0.3, 0.5 - 0.1j, 0, 1, 0, -2, 1, 2.0),
    (3, 0, 4, 0, 4, -1, 0, 2),
]


@pytest.mark.parametrize("poltype", ["helicity", "parity"])
@pytest.mark.parametrize("args", SW_ARGS)
def test_sw_default_is_treams_sign(args, poltype):
    explicit = sw.periodic_to_pw(*args, poltype=poltype, direction=_treams_sign(args[2]))
    assert sw.periodic_to_pw(*args, poltype=poltype) == explicit


@pytest.mark.parametrize("args", CW_ARGS)
def test_cw_default_is_treams_sign(args):
    explicit = cw.periodic_to_pw(*args, direction=_treams_sign(args[1]))
    assert cw.periodic_to_pw(*args) == explicit


def test_sw_direction_flips_sign():
    args = SW_ARGS[0]
    up = sw.periodic_to_pw(*args, direction=1)
    down = sw.periodic_to_pw(*args, direction=-1)
    assert np.isclose(down, -up, rtol=1e-14)


def test_cw_direction_flips_sign():
    args = CW_ARGS[0]
    up = cw.periodic_to_pw(*args, direction=1)
    down = cw.periodic_to_pw(*args, direction=-1)
    assert np.isclose(down, -up, rtol=1e-14)


def test_direction_broadcasts():
    kz = np.array([2.0, -2.0, 1 + 1j])
    res = sw.periodic_to_pw(0.3, 0.2, kz, 0, 2, 1, 0, 1.0, direction=np.array([1, -1, 1]))
    ref = [sw.periodic_to_pw(0.3, 0.2, k, 0, 2, 1, 0, 1.0, direction=d) for k, d in zip(kz, [1, -1, 1])]
    np.testing.assert_allclose(res, ref, rtol=1e-14)


@pytest.mark.parametrize("direction", [1, -1])
def test_sw_continuous_across_real_axis(direction):
    kz = -2.0
    above = sw.periodic_to_pw(0.3, 0.2, kz + EPS * 1j, 0, 3, 1, 0, 1.0, direction=direction)
    below = sw.periodic_to_pw(0.3, 0.2, kz - EPS * 1j, 0, 3, 1, 0, 1.0, direction=direction)
    assert abs(above - below) < 1e-7 * abs(above)


@pytest.mark.parametrize("direction", [1, -1])
def test_cw_continuous_across_real_axis(direction):
    ky = -0.5
    above = cw.periodic_to_pw(0.3, ky + EPS * 1j, 0, 0, 0, 1, 0, 2.0, direction=direction)
    below = cw.periodic_to_pw(0.3, ky - EPS * 1j, 0, 0, 0, 1, 0, 2.0, direction=direction)
    assert abs(above - below) < 1e-7 * abs(above)
