"""
Regression tests for the bugs fixed on fix/known-bugs (odd/tasks/known-bugs.md).
"""

import pytest

from src.analysis.materials import (
    Concrete01, Steel01, Steel02, Elastic, ElasticPPGap,
)


# --- S1: limit-state strain getters accept a curvature sign -----------------

NON_HYSTERETIC_MATERIALS = [
    Concrete01(1, "C", -30e6, -0.002, -20e6, -0.0035),
    Steel01(2, "S1", 500e6, 200e9, 0.01),
    Steel02(3, "S2", 500e6, 200e9, 0.01),
    Elastic(4, "E", 30e9),
    ElasticPPGap(5, "G", 200e9, 500e6, 0.0),
]


@pytest.mark.parametrize("mat", NON_HYSTERETIC_MATERIALS, ids=lambda m: type(m).__name__)
@pytest.mark.parametrize("sign", [1, -1])
def test_strain_getters_accept_sign(mat, sign):
    """The aggregator limit-state path calls get_*_strain(sign) on any Mz material."""
    assert mat.get_yield_strain(sign) == mat.get_yield_strain()
    assert mat.get_sl_strain(sign) == mat.get_sl_strain()
    assert mat.get_nc_strain(sign) == mat.get_nc_strain()
