import numpy as np
import pytest

from aether.environment.config import WorldConfig
from aether.environment.simulation import Environment

from aether.neural.senses import (
    SensoryInputs,
    apply_sensory_noise,
    external_senses,
    perceive,
    sample_environment,
    sensor_positions,
)


@pytest.fixture
def environment():
    return Environment.founded(
        WorldConfig(
            seed=42,
            width=128,
            height=128,
        )
    )


@pytest.fixture
def cell(environment):
    return environment.population[0]

def test_sensory_vector_shape(cell, environment):
    observation = perceive(cell, environment)

    assert isinstance(observation, SensoryInputs)
    assert observation.as_array().shape == (12,)


def test_sensory_vector_dtype(cell, environment):
    observation = perceive(cell, environment)

    assert observation.as_array().dtype == np.float64


def test_sensory_vector_bounds(environment):
    for cell in environment.population:
        values = perceive(cell, environment).as_array()

        assert np.all(np.isfinite(values))
        assert np.all(values >= 0.0)
        assert np.all(values <= 1.0)

def test_perception_is_deterministic(cell, environment):
    first = perceive(cell, environment)
    second = perceive(cell, environment)

    assert first == second


def test_substep_reproducibility(cell, environment):
    first = perceive(cell, environment, substep=3)
    second = perceive(cell, environment, substep=3)

    assert first == second


def test_invalid_substep(cell, environment):
    with pytest.raises(ValueError):
        perceive(cell, environment, substep=-1)

def test_sensor_positions_are_symmetric(cell):
    cell.orientation = 0.0

    left, right = sensor_positions(cell)

    assert left[0] == pytest.approx(right[0])

    assert cell.y - left[1] == pytest.approx(
        right[1] - cell.y
    )

    assert left[1] < cell.y
    assert right[1] > cell.y


def test_sensor_distance_is_equal(cell):
    left, right = sensor_positions(cell)

    origin = np.array([cell.x, cell.y])

    left_distance = np.linalg.norm(
        np.array(left) - origin
    )

    right_distance = np.linalg.norm(
        np.array(right) - origin
    )

    assert left_distance == pytest.approx(right_distance)
    assert left_distance > 0

def test_perfect_accuracy_has_no_noise():
    values = (0.2, 0.4, 0.6, 0.8)

    result = apply_sensory_noise(
        values,
        1.0,
        np.random.default_rng(42),
    )

    assert result == pytest.approx(values)


def test_noise_stays_normalized():
    values = (0.0, 1.0, 0.0, 1.0)

    rng = np.random.default_rng(42)

    for _ in range(100):
        result = apply_sensory_noise(
            values,
            0.5,
            rng,
        )

        assert all(0.0 <= value <= 1.0 for value in result)


def test_higher_accuracy_reduces_error():
    values = (0.5,) * 1000

    low_accuracy = apply_sensory_noise(
        values,
        0.5,
        np.random.default_rng(42),
    )

    high_accuracy = apply_sensory_noise(
        values,
        0.9,
        np.random.default_rng(42),
    )

    low_error = np.mean(
        np.abs(np.array(low_accuracy) - 0.5)
    )

    high_error = np.mean(
        np.abs(np.array(high_accuracy) - 0.5)
    )

    assert high_error < low_error

def test_outside_world_has_no_resources(environment):
    result = sample_environment(
        environment,
        (-10.0, -10.0),
    )

    assert result == (0.0, 0.0, 0.0)


def test_accessibility_is_binary(cell, environment):
    values = external_senses(cell, environment)

    assert values[4] in (0.0, 1.0)
    assert values[5] in (0.0, 1.0)


def test_accessibility_has_no_noise(cell, environment):
    actual = external_senses(cell, environment)
    perceived = perceive(cell, environment)

    assert perceived.accessibility_left == actual[4]
    assert perceived.accessibility_right == actual[5]

def test_dead_cell_cannot_perceive(cell, environment):
    cell.health = 0.0

    with pytest.raises(ValueError):
        perceive(cell, environment)


def test_perception_does_not_modify_cell(cell, environment):
    before = (
        cell.x,
        cell.y,
        cell.energy,
        cell.hydration,
        cell.nutrients,
        cell.waste,
        cell.health,
        cell.age,
        cell.orientation,
    )

    perceive(cell, environment)

    after = (
        cell.x,
        cell.y,
        cell.energy,
        cell.hydration,
        cell.nutrients,
        cell.waste,
        cell.health,
        cell.age,
        cell.orientation,
    )

    assert before == after


def test_perception_across_ticks(environment):
    for _ in range(5):
        environment.step()

        for cell in environment.population:
            if cell.is_alive:
                values = perceive(
                    cell,
                    environment,
                ).as_array()

                assert np.all(np.isfinite(values))
                assert np.all(values >= 0.0)
                assert np.all(values <= 1.0)