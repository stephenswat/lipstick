import pathlib

import pytest
import yaml

import lipstick.graph
import lipstick.schema

INVALID = pathlib.Path(__file__).parent / "models" / "invalid"


def reify(path):
    with open(path, "r") as f:
        model = lipstick.schema.TaskGraph(**yaml.safe_load(f))

    return lipstick.graph.reify(model)


@pytest.mark.parametrize(
    "name",
    [
        "duplicate_algorithm_edge",
        "duplicate_interconnect",
        "bidirectional_and_reverse",
    ],
)
def test_duplicate_edge(name):
    with pytest.raises(ValueError, match="Duplicate edge"):
        reify(INVALID / ("%s.yaml" % name))
