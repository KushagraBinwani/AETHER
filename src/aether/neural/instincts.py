"""Ancestral neural predispositions for Genesis organisms."""

import numpy as np

from .neural_genome import (
    INPUT_COUNT,
    HIDDEN_COUNT,
    OUTPUT_COUNT,
    NeuralGenome,
)


def create_ancestral_genome() -> NeuralGenome:
    """Construct the ancestral neural genome, N0."""

    w1 = np.zeros(
        (HIDDEN_COUNT, INPUT_COUNT),
        dtype=np.float64,
    )

    b1 = np.zeros(HIDDEN_COUNT, dtype=np.float64)

    w2 = np.zeros(
        (OUTPUT_COUNT, HIDDEN_COUNT),
        dtype=np.float64,
    )

    b2 = np.zeros(OUTPUT_COUNT, dtype=np.float64)

    # -----------------------------------------
    # Hidden layer
    # -----------------------------------------

    # H0: Energy availability
    w1[0, 0] = 3.0
    b1[0] = -1.2

    # H1: Hydration availability
    w1[1, 1] = 3.0
    b1[1] = -1.2

    # H2: Nutrient deficiency
    w1[2, 2] = -3.0
    b1[2] = 1.8

    # H3: Waste accumulation
    w1[3, 3] = 4.0
    b1[3] = -2.0

    # H4: Health deficiency
    w1[4, 4] = -4.0
    b1[4] = 3.2

    # H5: Thermal stress
    w1[5, 5] = 3.0
    b1[5] = -1.5

    # H6: Left accessibility
    w1[6, 10] = 2.0
    b1[6] = -1.0

    # H7: Right accessibility
    w1[7, 11] = 2.0
    b1[7] = -1.0

    # -----------------------------------------
    # Output layer
    # -----------------------------------------

    # O0: Movement throttle
    w2[0, 0] = 1.3
    w2[0, 1] = 0.9
    w2[0, 5] = -0.5
    w2[0, 6] = 0.9
    w2[0, 7] = 0.9
    b2[0] = -2.2

    # O1: Turning
    # Positive turn = right
    # Negative turn = left
    # Slight asymmetry prevents deadlock when both paths are blocked.
    w2[1, 6] = -1.3
    w2[1, 7] = 0.84
    b2[1] = 0.46 * np.tanh(1.0)

    # O2: Active excretion
    w2[2, 3] = 3.5
    b2[2] = -0.5

    # O3: Nutrient uptake
    w2[3, 2] = 2.5
    b2[3] = 0.3

    # O4: Cellular repair
    w2[4, 4] = 2.5
    w2[4, 0] = 1.3
    w2[4, 1] = 0.5
    b2[4] = -0.8

    return NeuralGenome(
        input_weights=tuple(w1.ravel().tolist()),
        hidden_biases=tuple(b1.tolist()),
        output_weights=tuple(w2.ravel().tolist()),
        output_biases=tuple(b2.tolist()),
    )


N0 = create_ancestral_genome()