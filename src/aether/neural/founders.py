"""Deterministic neural diversity for the Genesis population."""

from dataclasses import dataclass
from math import isfinite, sqrt

import numpy as np

from .instincts import N0
from .neural_genome import (
    NeuralGenome,
    INPUT_WEIGHT_COUNT,
    HIDDEN_BIAS_COUNT,
    OUTPUT_WEIGHT_COUNT,
    PARAMETER_COUNT,
    MIN_PARAMETER,
    MAX_PARAMETER,
)


NEURAL_SEED_STREAM = 402

MIN_CONNECTION_PROBABILITY = 0.05
MAX_CONNECTION_PROBABILITY = 1.0

MIN_WEIGHT_VARIATION = 0.15
MAX_WEIGHT_VARIATION = 0.65


@dataclass(frozen=True, slots=True)
class FounderProfile:
    """Initialization characteristics of a founding neural genome."""

    instinct_strength: float
    connection_probability: float
    weight_variation: float

    def __post_init__(self) -> None:
        limits = (
            ("instinct_strength", 0.0, 1.0),
            (
                "connection_probability",
                MIN_CONNECTION_PROBABILITY,
                MAX_CONNECTION_PROBABILITY,
            ),
            (
                "weight_variation",
                MIN_WEIGHT_VARIATION,
                MAX_WEIGHT_VARIATION,
            ),
        )

        for name, minimum, maximum in limits:
            value = getattr(self, name)

            if type(value) not in (int, float):
                raise TypeError(f"{name} must be numerical")

            if not isfinite(value) or not minimum <= value <= maximum:
                raise ValueError(
                    f"{name} must be between {minimum} and {maximum}"
                )


@dataclass(frozen=True, slots=True)
class NeuralFounder:
    """A founder's neural genome and initialization metadata."""

    genome: NeuralGenome
    profile: FounderProfile

    @property
    def active_connections(self) -> int:
        return sum(
            weight != 0.0
            for weight in (
                self.genome.input_weights
                + self.genome.output_weights
            )
        )

    @property
    def connection_density(self) -> float:
        total = INPUT_WEIGHT_COUNT + OUTPUT_WEIGHT_COUNT

        return self.active_connections / total


def generate_founder_profile(
    rng: np.random.Generator,
) -> FounderProfile:
    """Sample independent founder initialization characteristics."""

    return FounderProfile(
        instinct_strength=float(rng.uniform(0.0, 1.0)),
        connection_probability=float(
            rng.uniform(
                MIN_CONNECTION_PROBABILITY,
                MAX_CONNECTION_PROBABILITY,
            )
        ),
        weight_variation=float(
            rng.uniform(
                MIN_WEIGHT_VARIATION,
                MAX_WEIGHT_VARIATION,
            )
        ),
    )


def generate_neural_genome(
    profile: FounderProfile,
    rng: np.random.Generator,
) -> NeuralGenome:
    """Combine ancestral instincts with sparse neural variation."""

    ancestral = np.asarray(
        N0.flatten(),
        dtype=np.float64,
    )

    variation = rng.normal(
        loc=0.0,
        scale=profile.weight_variation,
        size=PARAMETER_COUNT,
    )

    # Identify connection weights independently of biases.
    weight_mask = np.zeros(
        PARAMETER_COUNT,
        dtype=bool,
    )

    weight_mask[:INPUT_WEIGHT_COUNT] = True

    output_start = INPUT_WEIGHT_COUNT + HIDDEN_BIAS_COUNT
    output_end = output_start + OUTPUT_WEIGHT_COUNT

    weight_mask[output_start:output_end] = True

    # Only previously inactive connections require activation.
    inactive = weight_mask & (ancestral == 0.0)

    activation = (
        rng.random(PARAMETER_COUNT)
        < profile.connection_probability
    )

    variation[inactive & ~activation] = 0.0

    alpha = profile.instinct_strength

    parameters = (
        alpha * ancestral
        + sqrt(1.0 - alpha**2) * variation
    )

    parameters = np.clip(
        parameters,
        MIN_PARAMETER,
        MAX_PARAMETER,
    )

    return NeuralGenome.from_flat(
        tuple(parameters.tolist())
    )


def generate_neural_founder(
    seed: int,
    cell_id: int,
) -> NeuralFounder:
    """Generate a reproducible neural founder for one organism."""

    if type(seed) is not int or seed < 0:
        raise ValueError("seed must be a non-negative integer")

    if type(cell_id) is not int or cell_id < 1:
        raise ValueError("cell_id must be a positive integer")

    rng = np.random.default_rng(
        [seed, NEURAL_SEED_STREAM, cell_id]
    )

    profile = generate_founder_profile(rng)

    genome = generate_neural_genome(
        profile,
        rng,
    )

    return NeuralFounder(
        genome=genome,
        profile=profile,
    )


def generate_neural_founders(
    seed: int,
    count: int = 500,
) -> list[NeuralFounder]:
    """Generate the neural founding population."""

    if type(seed) is not int or seed < 0:
        raise ValueError("seed must be a non-negative integer")

    if type(count) is not int or count < 0:
        raise ValueError("count must be a non-negative integer")

    return [
        generate_neural_founder(seed, cell_id)
        for cell_id in range(1, count + 1)
    ]