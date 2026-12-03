# Tests for units in model values. These tests were written before the
# feature exists (test-driven development), so they fail until the schema
# parses units.
#
# The conventions that these tests define:
#
#   - The base units are bytes (sizes) and bytes/s (bandwidths). A plain
#     number keeps its current meaning.
#   - "b" is a bit and "B" is a byte.
#   - SI prefixes are decimal (k = 10^3, M = 10^6, ...). The prefixes
#     Ki, Mi, Gi and Ti are binary (2^10, 2^20, 2^30, 2^40), for sizes and
#     for rates.
#   - A rate is written as "bps", "Bps" or "B/s" after the prefix.
#   - A space between the number and the unit is optional.
#   - A size unit on a bandwidth, or a rate unit on a size, is an error.
#
# The comparisons use ==, so the field type can be int, float or Fraction.
import pathlib
from fractions import Fraction

import pydantic
import pytest
from test_analytic import solve

import lipstick.schema
import lipstick.units

ANALYTIC = pathlib.Path(__file__).parent / "models" / "analytic"


def bandwidth(value):
    return lipstick.schema.Interconnect(
        source="a", destination="b", bandwidth=value
    ).bandwidth


def size(value):
    return lipstick.schema.DataType(size=value).size


@pytest.mark.parametrize(
    "value,expected",
    [
        # Plain numbers are bytes/s, as now.
        (5000, 5000),
        (5000.0, 5000),
        # Bits per second.
        ("1 Tbps", 125_000_000_000),
        ("400 Gbps", 50_000_000_000),
        ("100 Gbps", 12_500_000_000),
        ("10 Mbps", 1_250_000),
        ("8 kbps", 1_000),
        ("64 bps", 8),
        ("1 bps", 1),
        # Bytes per second, as "Bps".
        ("25 GBps", 25_000_000_000),
        ("3 kBps", 3_000),
        ("64 Bps", 64),
        # Bytes per second, as "B/s".
        ("25 GB/s", 25_000_000_000),
        ("5 MB/s", 5_000_000),
        ("3 kB/s", 3_000),
        ("64 B/s", 64),
        # Binary prefixes, bytes per second as "B/s".
        ("1 KiB/s", 1_024),
        ("1 MiB/s", 1_048_576),
        ("1 GiB/s", 1_073_741_824),
        ("1 TiB/s", 1_099_511_627_776),
        # Binary prefixes, bytes per second as "Bps".
        ("1 KiBps", 1_024),
        ("1 MiBps", 1_048_576),
        ("1 GiBps", 1_073_741_824),
        # Binary prefixes, bits per second.
        ("1 Kibps", 128),
        ("1 Mibps", 131_072),
        ("1 Gibps", 134_217_728),
        ("8 Tibps", 1_099_511_627_776),
        # Decimal numbers.
        ("2.5 GB/s", 2_500_000_000),
        ("12.5 GBps", 12_500_000_000),
        # No space between the number and the unit.
        ("100Gbps", 12_500_000_000),
        ("25GB/s", 25_000_000_000),
    ],
)
def test_bandwidth_units(value, expected):
    assert bandwidth(value) == expected


@pytest.mark.parametrize(
    "value,expected",
    [
        # Plain numbers are bytes, as now.
        (20_000_000, 20_000_000),
        (20_000_000.0, 20_000_000),
        # Bytes.
        ("512 B", 512),
        ("1 kB", 1_000),
        ("20 MB", 20_000_000),
        ("2 GB", 2_000_000_000),
        # Bits.
        ("8 b", 1),
        ("160 Mb", 20_000_000),
        ("4 b", 1),
        # Binary prefixes.
        ("1 KiB", 1_024),
        ("1 MiB", 1_048_576),
        ("2 GiB", 2_147_483_648),
        ("1 TiB", 1_099_511_627_776),
        ("8 Kib", 1_024),
        ("1 Gib", 134_217_728),
        # Decimal numbers and no space.
        ("1.5 MB", 1_500_000),
        ("20MB", 20_000_000),
    ],
)
def test_size_units(value, expected):
    assert size(value) == expected


@pytest.mark.parametrize(
    "value",
    [
        "20 MB",  # A size, not a rate.
        "100 furlongs",  # An unknown unit.
        "Gbps",  # No number.
        "100 Gbps extra",  # Text after the unit.
        "0 Gbps",  # Not positive.
        "-1 Gbps",  # Not positive.
        100.5,  # A float with a fractional part.
        None,  # Not a number or a string.
    ],
)
def test_bandwidth_invalid(value):
    with pytest.raises(pydantic.ValidationError):
        bandwidth(value)


@pytest.mark.parametrize(
    "value",
    [
        "100 Gbps",  # A rate, not a size.
        "20 MB/s",  # A rate, not a size.
        "20 parsecs",  # An unknown unit.
        "MB",  # No number.
        1.5,  # A float with a fractional part.
        None,  # Not a number or a string.
    ],
)
def test_size_invalid(value):
    with pytest.raises(pydantic.ValidationError):
        size(value)


def test_model_with_units():
    # The farm example with units gives the same result as the version with
    # plain numbers.
    assert solve(ANALYTIC / "ef_farm_units.yaml") == Fraction(500)


def test_unknown_prefix():
    # The regexes only pass known prefixes, but a direct call with an unknown
    # prefix must give a clear ValueError.
    with pytest.raises(ValueError, match="Unknown unit prefix"):
        lipstick.units.si_multiplier("P")
