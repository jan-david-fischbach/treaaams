"""Tests for the branch cut convention: a cut angle ``phi`` puts the cut along
``arg x = phi`` on the branch that contains the positive real axis."""

import numpy as np
import pytest

import treaaams
from treaaams import config, misc

ANGLES = [-np.pi, -0.75 * np.pi, -0.5 * np.pi, -0.1, 0.1, 0.5 * np.pi, 0.75 * np.pi, np.pi]
EPS = 1e-9


@pytest.mark.parametrize("phi", ANGLES)
def test_angled_sqrt_is_a_root(phi):
    x = np.exp(1j * np.linspace(-np.pi, np.pi, 41)) * 2.5
    np.testing.assert_allclose(misc.angled_sqrt(x, phi) ** 2, x, rtol=1e-14)


@pytest.mark.parametrize("phi", ANGLES)
def test_angled_sqrt_positive_real_axis(phi):
    assert misc.angled_sqrt(4.0, phi) == 2


@pytest.mark.parametrize("phi", ANGLES)
def test_angled_sqrt_cut_location(phi):
    def jump(angle):
        above = misc.angled_sqrt(np.exp(1j * (angle + EPS)), phi)
        below = misc.angled_sqrt(np.exp(1j * (angle - EPS)), phi)
        return abs(above - below)

    assert jump(phi) > 1.9
    for angle in (phi + 1, phi - 1, phi + np.pi):
        assert jump(angle) < 1e-8


def test_angled_sqrt_nan_tolerance():
    res = misc.angled_sqrt(
        np.exp(1j * np.array([-0.5 * np.pi + 1e-3, 0.5 * np.pi])), -0.5 * np.pi, 1e-2
    )
    assert np.isnan(res[0])
    assert not np.isnan(res[1])


def test_default_kz_cut():
    assert config.get_BRANCH_CUT_SQRT_KZ() == -0.5 * np.pi
    # real arguments give the root with non-negative imaginary part as in treams
    assert misc.wave_vec_z(0, 0, 2.0) == 2
    assert misc.wave_vec_z(3, 0, 2.0) == np.sqrt(5) * 1j


@pytest.fixture
def mie_n_cut():
    default = config.get_BRANCH_CUT_SQRT_MIE_N()
    yield config.set_BRANCH_CUT_SQRT_MIE_N
    config.set_BRANCH_CUT_SQRT_MIE_N(default)


@pytest.mark.parametrize("phi", [-0.5 * np.pi, 0.5 * np.pi, 0.9 * np.pi])
def test_mie_independent_of_cut_away_from_it(phi, mie_n_cut):
    """The refractive index sqrt(eps mu) of a lossy material is far from these cuts."""
    args = (2, [1.5 + 0.1j], [4 + 0.5j, 1], [1, 1], [0, 0])
    ref = treaaams.coeffs.mie(*args)
    mie_n_cut(phi)
    np.testing.assert_allclose(treaaams.coeffs.mie(*args), ref, rtol=1e-14)
