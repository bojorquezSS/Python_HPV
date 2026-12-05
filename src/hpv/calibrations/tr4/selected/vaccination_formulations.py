"""Change only selected Tr4 annual vaccination nodes; preserve all other inputs."""
from dataclasses import replace

import numpy as np

from hpv.models.tr4.parameters import annual_vaccination_nodes
from hpv.models.tr4.vaccination import VACCINATION_FORMULATIONS
from hpv.calibrations.tr4.shared._contracts_m0 import _readonly


def annual_nodes(years, *, vaccination_formulation="weighted_coverage"):
    """Compatibility view of the model's annual parameter provider."""
    if not np.array_equal(np.asarray(years), np.arange(2016, 2024)):
        raise ValueError("Selected F1/G vaccination requires exactly 2016-2023")
    return annual_vaccination_nodes(years, vaccination_formulation=vaccination_formulation)


def with_vaccination_formulation(candidate, *, vaccination_formulation="weighted_coverage"):
    """Always rebuild from original coverage/populations, so application is idempotent."""
    inputs = candidate["inputs"]
    nodes = annual_nodes(inputs.observations.years, vaccination_formulation=vaccination_formulation)
    segments = []
    for segment in inputs.segments:
        indices = segment.observations.years - 2016
        # Both scientific provider segments must preserve the original historical inputs.
        np.testing.assert_array_equal(segment.metadata["coverage"], nodes["coverage_f"][indices])
        np.testing.assert_array_equal(segment.metadata["vaccination_weights"], nodes["weights"][indices])
        metadata = dict(segment.metadata, vaccination_formulation=vaccination_formulation,
                        effective_coverage_f=nodes["effective_coverage_f"][indices].tolist(),
                        vaccination_flow="k_f*Sf; no additional population weight")
        segments.append(replace(segment, k_f=_readonly(nodes["k_f"][indices]), metadata=metadata))
    changed = replace(inputs, segments=tuple(segments))
    return dict(candidate, inputs=changed, vaccination_formulation=vaccination_formulation,
                vaccination_nodes=nodes)
