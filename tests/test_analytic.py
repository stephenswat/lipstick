import pathlib
from fractions import Fraction

import pytest
import yaml
import z3

import lipstick.graph
import lipstick.schema
import lipstick.solve

ANALYTIC = pathlib.Path(__file__).parent / "models" / "analytic"

# Each expected value comes from reasoning about the model, not from a
# measurement. The derivation is in a comment at the top of each file.
CASES = [
    (ANALYTIC / "single_device.yaml", Fraction(100)),
    (ANALYTIC / "chain_one_device.yaml", Fraction(75)),
    (ANALYTIC / "string_source_every_device.yaml", Fraction(150)),
    (ANALYTIC / "pinned_source_unreachable.yaml", Fraction(0)),
    (ANALYTIC / "pinned_sink_unreachable.yaml", Fraction(0)),
    (ANALYTIC / "link_limited.yaml", Fraction(100)),
    (ANALYTIC / "round_trip_full_duplex.yaml", Fraction(50)),
    (ANALYTIC / "round_trip_half_duplex.yaml", Fraction(100, 3)),
    (ANALYTIC / "specialised_devices.yaml", Fraction(100)),
    (ANALYTIC / "chain_bottleneck.yaml", Fraction(10)),
    (ANALYTIC / "parallel_paths.yaml", Fraction(100)),
    (ANALYTIC / "link_shared_by_types.yaml", Fraction(75)),
    (ANALYTIC / "pass_through_switch.yaml", Fraction(100)),
    # 12.5 GB/s / 50 MB = 250 events/s on each 100G uplink, for two servers.
    (ANALYTIC / "ef_farm_example.yaml", Fraction(500)),
]


def solve(path):
    with open(path, "r") as f:
        model = lipstick.schema.TaskGraph(**yaml.safe_load(f))

    sol = lipstick.solve.optimize_task_graph(lipstick.graph.reify(model))
    assert sol is not None

    value, _ = sol

    if isinstance(value, z3.IntNumRef):
        return Fraction(value.as_long())
    elif isinstance(value, z3.RatNumRef):
        return value.as_fraction()
    else:
        raise TypeError("Unexpected Z3 value %s" % str(value))


@pytest.mark.parametrize("path,expected", CASES, ids=[p.stem for p, _ in CASES])
def test_analytic(path, expected):
    assert solve(path) == expected


def test_thesis_example():
    # A string source makes A free on d2, where k1 is almost free
    # (5e11 events/s). So:
    #
    #   - d2 runs k2 at its full 10 events/s, and C sinks on d2.
    #   - The link carries 100 events/s of B from d2 to d1.
    #   - d1 runs k1 for y events and k2 for y + 100 events:
    #     y/5000 + (y + 100)/10000 <= 1, so y = 3300.
    #
    # Total: 3300 + 100 + 10 = 3410. The time that d2 spends on k1 is not
    # exactly zero, so the solver result is slightly below 3410.
    assert float(solve(ANALYTIC / "thesis_example.yaml")) == pytest.approx(
        3410, rel=1e-9
    )
