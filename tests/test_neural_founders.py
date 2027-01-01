"""Tests for ancestral instincts and neural founder diversity."""

from dataclasses import replace

import numpy as np
import pytest

from aether.neural.brain import Brain
from aether.neural.founders import (
    FounderProfile,
    generate_neural_founder,
    generate_neural_founders,
    generate_neural_genome,
)
from aether.neural.instincts import N0
from aether.neural.neural_genome import (
    MAX_PARAMETER,
    MIN_PARAMETER,
    PARAMETER_COUNT,
)
from aether.neural.senses import SensoryInputs


@pytest.fixture
def reference():
    return SensoryInputs(
        energy=0.5,
        hydration=0.8,
        nutrients=0.5,
        waste=0.0,
        health=1.0,
        thermal_stress=0.0,
        nutrients_left=0.5,
        nutrients_right=0.5,
        moisture_left=0.5,
        moisture_right=0.5,
        accessibility_left=1.0,
        accessibility_right=1.0,
    )


@pytest.fixture(scope="module")
def founders():
    return generate_neural_founders(42, 500)


def test_ancestral_genome():
    assert len(N0.flatten()) == PARAMETER_COUNT


def test_ancestral_sparsity():
    parameters = np.array(N0.flatten())

    assert np.count_nonzero(parameters) == 33


def test_energy_conservation(reference):
    brain = Brain(N0)

    low = brain.decide(replace(reference, energy=0.02))
    high = brain.decide(replace(reference, energy=1.0))

    assert low.throttle < high.throttle


def test_dehydration_response(reference):
    brain = Brain(N0)

    dehydrated = brain.decide(
        replace(reference, hydration=0.02)
    )

    healthy = brain.decide(reference)

    assert dehydrated.throttle < healthy.throttle


def test_nutrient_regulation(reference):
    brain = Brain(N0)

    low = brain.decide(replace(reference, nutrients=0.02))
    high = brain.decide(replace(reference, nutrients=1.0))

    assert low.nutrient_uptake > high.nutrient_uptake


def test_waste_regulation(reference):
    brain = Brain(N0)

    efforts = [
        brain.decide(
            replace(reference, waste=float(waste))
        ).excretion
        for waste in np.linspace(0, 1, 21)
    ]

    assert all(
        a < b
        for a, b in zip(efforts, efforts[1:])
    )


def test_repair_response(reference):
    brain = Brain(N0)

    healthy = brain.decide(reference)

    injured = brain.decide(
        replace(reference, health=0.2)
    )

    assert injured.repair > healthy.repair


def test_repair_energy_dependence(reference):
    brain = Brain(N0)

    injured = brain.decide(
        replace(reference, health=0.2)
    )

    starving = brain.decide(
        replace(reference, health=0.2, energy=0.02)
    )

    assert starving.repair < injured.repair


def test_thermal_response(reference):
    brain = Brain(N0)

    stressed = brain.decide(
        replace(reference, thermal_stress=1.0)
    )

    assert stressed.throttle < brain.decide(reference).throttle


def test_clear_path_turning(reference):
    decision = Brain(N0).decide(reference)

    assert decision.turn == pytest.approx(0.0, abs=1e-12)


def test_obstacle_avoidance(reference):
    brain = Brain(N0)

    left = brain.decide(
        replace(reference, accessibility_left=0.0)
    )

    right = brain.decide(
        replace(reference, accessibility_right=0.0)
    )

    assert left.turn > 0
    assert right.turn < 0


def test_double_obstruction(reference):
    brain = Brain(N0)

    blocked = brain.decide(
        replace(
            reference,
            accessibility_left=0.0,
            accessibility_right=0.0,
        )
    )

    assert abs(blocked.turn) > 0.1
    assert blocked.throttle < brain.decide(reference).throttle


def test_ancestral_navigation_neutrality(reference):
    brain = Brain(N0)

    left = replace(
        reference,
        nutrients_left=1.0,
        nutrients_right=0.0,
        moisture_left=1.0,
        moisture_right=0.0,
    )

    right = replace(
        reference,
        nutrients_left=0.0,
        nutrients_right=1.0,
        moisture_left=0.0,
        moisture_right=1.0,
    )

    assert brain.decide(left) == brain.decide(right)


def test_founder_count(founders):
    assert len(founders) == 500


def test_genetic_uniqueness(founders):
    assert len({f.genome for f in founders}) == 500


def test_deterministic_founders(founders):
    assert founders == generate_neural_founders(42, 500)


def test_population_independence(founders):
    larger = generate_neural_founders(42, 1000)

    assert founders == larger[:500]


def test_different_seeds(founders):
    assert founders != generate_neural_founders(43, 500)


def test_individual_founder_generation(founders):
    assert founders[73] == generate_neural_founder(42, 74)


def test_parameter_boundaries(founders):
    for founder in founders:
        parameters = np.array(founder.genome.flatten())

        assert np.all(np.isfinite(parameters))
        assert np.all(parameters >= MIN_PARAMETER)
        assert np.all(parameters <= MAX_PARAMETER)


def test_connection_density(founders):
    for founder in founders:
        assert 0.0 <= founder.connection_density <= 1.0
        assert 0 <= founder.active_connections <= 136


def test_complete_ancestral_inheritance():
    profile = FounderProfile(
        instinct_strength=1.0,
        connection_probability=0.8,
        weight_variation=0.5,
    )

    genome = generate_neural_genome(
        profile,
        np.random.default_rng(42),
    )

    assert genome == N0


def test_founder_diversity(founders):
    strengths = np.array([
        f.profile.instinct_strength for f in founders
    ])

    densities = np.array([
        f.connection_density for f in founders
    ])

    assert strengths.std() > 0.2
    assert densities.std() > 0.15


def test_behavioural_diversity(founders, reference):
    decisions = [
        Brain(f.genome).decide(reference)
        for f in founders
    ]

    assert len(set(decisions)) > 450


@pytest.mark.parametrize("seed", [-1, True, 1.5])
def test_invalid_seed(seed):
    with pytest.raises(ValueError):
        generate_neural_founders(seed, 10)


@pytest.mark.parametrize("count", [-1, True, 1.5])
def test_invalid_count(count):
    with pytest.raises(ValueError):
        generate_neural_founders(42, count)


@pytest.mark.parametrize("cell_id", [0, -1, True, 1.5])
def test_invalid_cell_id(cell_id):
    with pytest.raises(ValueError):
        generate_neural_founder(42, cell_id)


@pytest.mark.parametrize(
    "field,value",
    [
        ("instinct_strength", -0.1),
        ("instinct_strength", 1.1),
        ("connection_probability", 0.0),
        ("connection_probability", 1.1),
        ("weight_variation", 0.1),
        ("weight_variation", 0.7),
        ("weight_variation", float("nan")),
        ("instinct_strength", float("inf")),
    ],
)
def test_invalid_profile(field, value):
    profile = FounderProfile(0.5, 0.5, 0.4)

    with pytest.raises(ValueError):
        replace(profile, **{field: value})


def test_empty_population():
    assert generate_neural_founders(42, 0) == []