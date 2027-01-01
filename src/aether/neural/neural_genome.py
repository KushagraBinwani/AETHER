"""Inheritable neural parameters for AETHER organisms."""

from dataclasses import dataclass
from math import isfinite

import numpy as np


# Neural network architecture
INPUT_COUNT = 12
HIDDEN_COUNT = 8
OUTPUT_COUNT = 5


# Parameter dimensions
INPUT_WEIGHT_COUNT = INPUT_COUNT * HIDDEN_COUNT
HIDDEN_BIAS_COUNT = HIDDEN_COUNT

OUTPUT_WEIGHT_COUNT = HIDDEN_COUNT * OUTPUT_COUNT
OUTPUT_BIAS_COUNT = OUTPUT_COUNT


PARAMETER_COUNT = (
    INPUT_WEIGHT_COUNT
    + HIDDEN_BIAS_COUNT
    + OUTPUT_WEIGHT_COUNT
    + OUTPUT_BIAS_COUNT
)


# Evolutionary parameter boundaries
MIN_PARAMETER = -5.0
MAX_PARAMETER = 5.0


@dataclass(frozen=True, slots=True)
class NeuralGenome:
    """Immutable inherited neural connection parameters."""

    input_weights: tuple[float, ...]
    hidden_biases: tuple[float, ...]

    output_weights: tuple[float, ...]
    output_biases: tuple[float, ...]

    def __post_init__(self) -> None:
        groups = (
            ("input_weights", self.input_weights, INPUT_WEIGHT_COUNT),
            ("hidden_biases", self.hidden_biases, HIDDEN_BIAS_COUNT),
            ("output_weights", self.output_weights, OUTPUT_WEIGHT_COUNT),
            ("output_biases", self.output_biases, OUTPUT_BIAS_COUNT),
        )

        for name, values, expected in groups:
            if not isinstance(values, tuple):
                raise TypeError(f"{name} must be a tuple")

            if len(values) != expected:
                raise ValueError(
                    f"{name} must contain {expected} parameters"
                )

            for value in values:
                if type(value) not in (int, float):
                    raise TypeError(
                        f"{name} must contain numerical values"
                    )

                if not isfinite(value):
                    raise ValueError(
                        f"{name} must contain finite values"
                    )

                if not MIN_PARAMETER <= value <= MAX_PARAMETER:
                    raise ValueError(
                        f"{name} contains an invalid parameter"
                    )

    def flatten(self) -> tuple[float, ...]:
        """Return parameters in canonical inheritance order."""

        return (
            self.input_weights
            + self.hidden_biases
            + self.output_weights
            + self.output_biases
        )

    @classmethod
    def from_flat(
        cls,
        parameters: tuple[float, ...],
    ) -> "NeuralGenome":
        """Reconstruct a neural genome from flattened parameters."""

        if len(parameters) != PARAMETER_COUNT:
            raise ValueError(
                f"Expected {PARAMETER_COUNT} neural parameters"
            )

        a = INPUT_WEIGHT_COUNT
        b = a + HIDDEN_BIAS_COUNT
        c = b + OUTPUT_WEIGHT_COUNT

        return cls(
            input_weights=parameters[:a],
            hidden_biases=parameters[a:b],
            output_weights=parameters[b:c],
            output_biases=parameters[c:],
        )

    def as_matrices(
        self,
    ) -> tuple[
        np.ndarray,
        np.ndarray,
        np.ndarray,
        np.ndarray,
    ]:
        """Convert inherited parameters into neural computation matrices."""

        w1 = np.asarray(
            self.input_weights,
            dtype=np.float64,
        ).reshape(HIDDEN_COUNT, INPUT_COUNT)

        b1 = np.asarray(
            self.hidden_biases,
            dtype=np.float64,
        )

        w2 = np.asarray(
            self.output_weights,
            dtype=np.float64,
        ).reshape(OUTPUT_COUNT, HIDDEN_COUNT)

        b2 = np.asarray(
            self.output_biases,
            dtype=np.float64,
        )

        return w1, b1, w2, b2


# Reference genome for testing neural computations
ZERO_NEURAL_GENOME = NeuralGenome(
    input_weights=(0.0,) * INPUT_WEIGHT_COUNT,
    hidden_biases=(0.0,) * HIDDEN_BIAS_COUNT,
    output_weights=(0.0,) * OUTPUT_WEIGHT_COUNT,
    output_biases=(0.0,) * OUTPUT_BIAS_COUNT,
)