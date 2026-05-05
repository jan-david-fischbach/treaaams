import treaaams

def test_complex_mie():
    """Test that mie coefficients can be calculated for complex frequencies."""

    k0 = 1+0.1j
    sphere = treaaams.TMatrix.sphere(lmax=2, k0=k0, materials=[2,1], radii=[1], poltype='parity')