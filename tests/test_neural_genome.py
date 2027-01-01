from dataclasses import FrozenInstanceError, replace

import numpy as np
import pytest

from aether.neural.neural_genome import (
    NeuralGenome,
    ZERO_NEURAL_GENOME,
    INPUT_COUNT,
    HIDDEN_COUNT,
    OUTPUT_COUNT,
    PARAMETER_COUNT,
)


def test_architecture():
    assert INPUT_COUNT == 12
    assert HIDDEN_COUNT == 8
    assert OUTPUT_COUNT == 5
    assert PARAMETER_COUNT == 149


def test_zero_genome():
    assert all(
        value == 0.0
        for value in ZERO_NEURAL_GENOME.flatten()
    )


def test_genome_immutability():
    with pytest.raises(FrozenInstanceError):
        ZERO_NEURAL_GENOME.input_weights = ()


def test_parameter_count():
    assert len(ZERO_NEURAL_GENOME.flatten()) == 149


def test_matrix_dimensions():
    w1, b1, w2, b2 = ZERO_NEURAL_GENOME.as_matrices()

    assert w1.shape == (8, 12)
    assert b1.shape == (8,)
    assert w2.shape == (5, 8)
    assert b2.shape == (5,)


def test_matrix_precision():
    for matrix in ZERO_NEURAL_GENOME.as_matrices():
        assert matrix.dtype == np.float64


def test_flatten_reconstruction():
    rng = np.random.default_rng(42)

    parameters = tuple(
        rng.uniform(-1, 1, PARAMETER_COUNT).tolist()
    )

    genome = NeuralGenome.from_flat(parameters)

    assert genome.flatten() == parameters
    assert NeuralGenome.from_flat(genome.flatten()) == genome


def test_parameter_order():
    parameters = tuple(
        i / 149 for i in range(149)
    )

    genome = NeuralGenome.from_flat(parameters)

    assert genome.input_weights == parameters[:96]
    assert genome.hidden_biases == parameters[96:104]
    assert genome.output_weights == parameters[104:144]
    assert genome.output_biases == parameters[144:]


@pytest.mark.parametrize("count", [0, 148, 150, 200])
def test_invalid_parameter_count(count):
    with pytest.raises(ValueError):
        NeuralGenome.from_flat((0.0,) * count)


@pytest.mark.parametrize(
    "value",
    [-5.01, 5.01, float("nan"), float("inf"), float("-inf")],
)
def test_invalid_parameter_values(value):
    parameters = (value,) + (0.0,) * 148

    with pytest.raises(ValueError):
        NeuralGenome.from_flat(parameters)


@pytest.mark.parametrize("value", [True, False, "0.5", None])
def test_invalid_parameter_types(value):
    parameters = (value,) + (0.0,) * 148

    with pytest.raises(TypeError):
        NeuralGenome.from_flat(parameters)


def test_parameter_boundaries():
    for value in (-5.0, 5.0):
        genome = NeuralGenome.from_flat(
            (value,) * PARAMETER_COUNT
        )

        assert genome.flatten()[0] == value


def test_mutable_weights_rejected():
    with pytest.raises(TypeError):
        replace(
            ZERO_NEURAL_GENOME,
            input_weights=[0.0] * 96,
        )


def test_matrix_independence():
    genome = ZERO_NEURAL_GENOME

    w1, _, _, _ = genome.as_matrices()

    w1[0, 0] = 3.0

    assert genome.input_weights[0] == 0.0