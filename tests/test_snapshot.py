import pathlib
from fractions import Fraction

import pytest
from test_analytic import solve

SNAPSHOT = pathlib.Path(__file__).parent / "models" / "snapshot"

# These expected values are NOT derived. They are the results that the solver
# gave when the tests were written (December 2026), and they only detect a
# change in behaviour. If a change is intended, check the new value and
# update it here.
#
# graph.py computes link ratios with float division, so some results contain
# float rounding errors (for example 276337500000000003 / 18250000000000000).
# The comparison uses a small relative tolerance, so that a change to exact
# arithmetic does not break these tests.
CASES = [
    (SNAPSHOT / "farm_cpu_gpu.yaml", Fraction(233100, 227)),
    (
        SNAPSHOT / "heterogeneous_chain.yaml",
        Fraction(109570813333333330961504, 1921342013888888865775),
    ),
    (
        SNAPSHOT / "mesh_string_endpoints.yaml",
        Fraction(276337500000000003, 18250000000000000),
    ),
    (SNAPSHOT / "two_tier_network.yaml", Fraction(1405, 4)),
    (SNAPSHOT / "traccc.yaml", Fraction(1319393702907, 130123547350)),
]


@pytest.mark.parametrize("path,expected", CASES, ids=[p.stem for p, _ in CASES])
def test_snapshot(path, expected):
    assert float(solve(path)) == pytest.approx(float(expected), rel=1e-12)
