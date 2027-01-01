from dataclasses import replace

import numpy as np
import pytest

from aether.neural.brain import (
    Brain,
    NeuralActivity,
    NeuralDecision,
    sigmoid,
)

from aether.neural.neural_genome import (
    NeuralGenome,
    ZERO_NEURAL_GENOME,
    PARAMETER_COUNT,
)

from aether.neural.senses import SensoryInputs


@pytest.fixture
def senses():
    return SensoryInputs(
        energy=0.5,
        hydration=0.8,
        nutrients=0.5,
        waste=0.0,
        health=1.0,
        thermal_stress=0.0,
        nutrients_left=0.7,
        nutrients_right=0.3,
        moisture_left=0.4,
        moisture_right=0.6,
        accessibility_left=1.0,
        accessibility_right=1.0,
    )


@pytest.fixture
def random_genome():
    rng = np.random.default_rng(42)

    parameters = tuple(
        rng.normal(0.0, 0.4, PARAMETER_COUNT).tolist()
    )

    return NeuralGenome.from_flat(parameters)


def test_sigmoid_zero():
    assert sigmoid(0.0) == 0.5


def test_sigmoid_extremes():
    assert sigmoid(1000.0) == pytest.approx(1.0)
    assert sigmoid(-1000.0) == pytest.approx(0.0)


def test_sigmoid_symmetry():
    assert sigmoid(2.0) == pytest.approx(
        1.0 - sigmoid(-2.0)
    )


def test_zero_brain(senses):
    brain = Brain(ZERO_NEURAL_GENOME)

    decision = brain.decide(senses)

    assert decision.throttle == 0.5
    assert decision.turn == 0.0
    assert decision.excretion == 0.5
    assert decision.nutrient_uptake == 0.5
    assert decision.repair == 0.5


def test_deterministic_decisions(senses, random_genome):
    brain = Brain(random_genome)

    assert brain.decide(senses) == brain.decide(senses)


def test_identical_genomes(senses, random_genome):
    first = Brain(random_genome)

    second = Brain(
        NeuralGenome.from_flat(random_genome.flatten())
    )

    assert first.decide(senses) == second.decide(senses)


def test_neural_activity(senses, random_genome):
    activity = Brain(random_genome).observe(senses)

    assert isinstance(activity, NeuralActivity)
    assert isinstance(activity.decision, NeuralDecision)

    assert len(activity.inputs) == 12
    assert len(activity.hidden) == 8
    assert len(activity.raw_outputs) == 5


def test_observation_consistency(senses, random_genome):
    brain = Brain(random_genome)

    assert brain.observe(senses).decision == brain.decide(senses)


def test_hidden_activation_bounds(senses, random_genome):
    activity = Brain(random_genome).observe(senses)

    assert all(
        -1.0 <= value <= 1.0
        for value in activity.hidden
    )


def test_action_bounds(senses):
    rng = np.random.default_rng(42)

    for _ in range(100):
        parameters = tuple(
            rng.uniform(-5, 5, PARAMETER_COUNT).tolist()
        )

        brain = Brain(
            NeuralGenome.from_flat(parameters)
        )

        d = brain.decide(senses)

        assert 0.0 <= d.throttle <= 1.0
        assert -1.0 <= d.turn <= 1.0
        assert 0.0 <= d.excretion <= 1.0
        assert 0.0 <= d.nutrient_uptake <= 1.0
        assert 0.0 <= d.repair <= 1.0


def test_known_neural_pathway(senses):
    parameters = [0.0] * PARAMETER_COUNT

    # Energy input -> hidden neuron 0
    parameters[0] = 1.0

    # Hidden neuron 0 -> throttle output
    parameters[104] = 1.0

    genome = NeuralGenome.from_flat(tuple(parameters))
    brain = Brain(genome)

    decision = brain.decide(senses)

    expected = sigmoid(float(np.tanh(senses.energy)))

    assert decision.throttle == pytest.approx(expected)
    assert decision.turn == 0.0
    assert decision.excretion == 0.5
    assert decision.nutrient_uptake == 0.5
    assert decision.repair == 0.5


def test_energy_responsiveness(senses):
    parameters = [0.0] * PARAMETER_COUNT

    parameters[0] = 2.0
    parameters[104] = 2.0

    brain = Brain(
        NeuralGenome.from_flat(tuple(parameters))
    )

    low = brain.decide(replace(senses, energy=0.1))
    high = brain.decide(replace(senses, energy=0.9))

    assert high.throttle > low.throttle


def test_output_bias(senses):
    genome = replace(
        ZERO_NEURAL_GENOME,
        output_biases=(1.0, -1.0, 2.0, -2.0, 0.0),
    )

    decision = Brain(genome).decide(senses)

    assert decision.throttle == pytest.approx(sigmoid(1.0))
    assert decision.turn == pytest.approx(np.tanh(-1.0))
    assert decision.excretion == pytest.approx(sigmoid(2.0))
    assert decision.nutrient_uptake == pytest.approx(sigmoid(-2.0))
    assert decision.repair == 0.5


def test_genome_unchanged(senses, random_genome):
    brain = Brain(random_genome)

    before = brain.genome.flatten()

    for _ in range(100):
        brain.decide(senses)

    assert brain.genome.flatten() == before


@pytest.mark.parametrize(
    "value",
    [-0.1, 1.1, float("nan"), float("inf")],
)
def test_invalid_sensory_inputs(senses, value):
    brain = Brain(ZERO_NEURAL_GENOME)

    with pytest.raises(ValueError):
        brain.decide(replace(senses, energy=value))


def test_invalid_genome():
    with pytest.raises(TypeError):
        Brain(None)


@pytest.mark.parametrize(
    "field,value",
    [
        ("throttle", 1.1),
        ("turn", -1.1),
        ("excretion", -0.1),
        ("nutrient_uptake", 2.0),
        ("repair", float("nan")),
    ],
)
def test_invalid_decisions(field, value):
    decision = NeuralDecision(
        throttle=0.5,
        turn=0.0,
        excretion=0.5,
        nutrient_uptake=0.5,
        repair=0.5,
    )

    with pytest.raises(ValueError):
        replace(decision, **{field: value})