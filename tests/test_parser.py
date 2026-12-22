import pytest
import numpy as np
from labkit.parser import NgspiceParser

def test_parse_wrdata_real():
    content = """
    0.000000e+00  1.234567e+00
    1.000000e-03  2.345678e+00
    """
    res = NgspiceParser.parse_wrdata(content)
    assert "sweep" in res
    assert "vec_1" in res
    np.testing.assert_allclose(res["sweep"], [0.0, 1e-3])
    np.testing.assert_allclose(res["vec_1"], [1.234567, 2.345678])

def test_parse_wrdata_complex():
    content = """
    1.000000e+01  1.000000e+00  0.000000e+00
    2.000000e+01  0.500000e+00 -0.500000e+00
    """
    res = NgspiceParser.parse_wrdata(content)
    assert "sweep" in res
    assert "vec_1" in res
    np.testing.assert_allclose(res["sweep"], [10.0, 20.0])
    np.testing.assert_allclose(res["vec_1"], [1.0 + 0j, 0.5 - 0.5j])
