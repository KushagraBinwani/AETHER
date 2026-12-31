"""Sensory perception for individual AETHER organisms."""

from dataclasses import dataclass
from math import cos, sin, pi

import numpy as np

from aether.organisms.cell import ProtoCell
from aether.organisms.physiology import calculate_physiology
from aether.organisms.survival import calculate_stress
from aether.environment.simulation import Environment
from aether.organisms.movement import path_accessible

# Angular offset for each directional sensor (left and right) relative to the organism's orientation.
SENSOR_ANGLE = pi/4 # 45 degrees in radians

# Nutrient density producing a half-strength sensory signal.
NUTRIENT_HALF_SATURATION = 10.0 

# Sensory measurement noise scaling.
SENSORY_NOISE_SCALE = 0.20

@dataclass(frozen=True, slots=True)
class SensoryInputs:
    """A snapshot of an organism's current sensory observations."""

    # Internal perception
    energy: float
    hydration: float
    nutrients: float
    waste: float
    health: float
    thermal_stress: float

    # External perception
    nutrients_left: float
    nutrients_right: float

    moisture_left: float
    moisture_right: float

    accessibility_left: float
    accessibility_right: float

    def as_array(self) -> np.ndarray:
        """Convert sensory observations into a neural input vector."""

        return np.array(
            [
                self.energy,
                self.hydration,
                self.nutrients,
                self.waste,
                self.health,
                self.thermal_stress,

                self.nutrients_left,
                self.nutrients_right,

                self.moisture_left,
                self.moisture_right,

                self.accessibility_left,
                self.accessibility_right,
            ],
            dtype=np.float64,
        )

def internal_senses(
    cell: ProtoCell,
    environment: Environment,
) -> tuple[float, float, float, float, float, float]:
    """Measure the organism's internal physiological condition."""

    physiology = calculate_physiology(cell)

    shape = environment.world.soil.ground.shape

    row, column = environment.world.space.grid_index(
        cell.x,
        cell.y,
        shape,
    )

    temperature = float(
        environment.weather.temperature[row, column]
    )

    stress = calculate_stress(
        cell,
        physiology,
        temperature,
        environment.config.physiology,
    )

    return (
        physiology.energy_saturation,
        physiology.hydration_saturation,
        physiology.nutrient_saturation,
        physiology.waste_saturation,
        cell.health / 100.0,
        stress.thermal,
    )

def sensor_positions(
    cell: ProtoCell,
) -> tuple[tuple[float, float], tuple[float, float]]:
    """Calculate the positions of the left and right directional sensors."""

    distance = cell.phenotype.sensory_range

    left_angle = cell.orientation - SENSOR_ANGLE
    right_angle = cell.orientation + SENSOR_ANGLE

    left = (
        cell.x + distance * cos(left_angle),
        cell.y + distance * sin(left_angle),
    )
    right = (
        cell.x + distance * cos(right_angle),
        cell.y + distance * sin(right_angle),
    )
    return left, right

def sample_environment(
    environment: Environment,
    position: tuple[float, float],
) -> tuple[float, float, float]:
    """Measure nutrient density, moisture and local accessibility."""

    x, y = position

    space = environment.world.space

    # Receptors outside the physical world.
    if not space.contains(x, y):
        return 0.0, 0.0, 0.0

    shape = environment.world.soil.ground.shape

    tile = space.grid_index(x, y, shape)

    # Currently inaccessible aquatic terrain.
    if not environment.terrestrial(tile):
        return 0.0, 0.0, 0.0

    # Physical area represented by one environmental tile.
    dy, dx = environment.spacing

    tile_area = dx * dy

    # Convert absolute nutrient stock into density.
    stock = float(
        environment.resources.nutrients[tile]
    )

    density = stock / tile_area

    # Normalize nutrient density.
    nutrient_signal = (
        density / (density + NUTRIENT_HALF_SATURATION)
    )

    # Environmental moisture is already normalized.
    moisture_signal = float(
        environment.resources.moisture[tile]
    )

    return (
        nutrient_signal,
        moisture_signal,
        1.0,
    )

def external_senses(
    cell: ProtoCell,
    environment: Environment,
) -> tuple[float, float, float, float, float, float]:
    """Measure environmental conditions through bilateral receptors."""

    left, right = sensor_positions(cell)

    left_nutrients, left_moisture, _ = sample_environment(
        environment,
        left,
    )

    right_nutrients, right_moisture, _ = sample_environment(
        environment,
        right,
    )

    left_access = float(
        path_accessible(cell, environment, left)
    )

    right_access = float(
        path_accessible(cell, environment, right)
    )

    return (
        left_nutrients,
        right_nutrients,

        left_moisture,
        right_moisture,

        left_access,
        right_access,
    )

def apply_sensory_noise(
    values: tuple[float, ...],
    accuracy: float,
    rng: np.random.Generator,
) -> tuple[float, ...]:
    """Apply bounded measurement error to sensory observations."""

    if not 0.0 <= accuracy <= 1.0:
        raise ValueError(
            "Sensory accuracy must be between 0 and 1"
        )

    deviation = (
        SENSORY_NOISE_SCALE * (1.0 - accuracy)
    )

    if deviation == 0.0:
        return values

    observations = np.asarray(
        values,
        dtype=np.float64,
    )

    noise = rng.normal(
        loc=0.0,
        scale=deviation,
        size=observations.shape,
    )

    noisy_observations = np.clip(
        observations + noise,
        0.0,
        1.0,
    )

    return tuple(
        float(value)
        for value in noisy_observations
    )

def perceive(
    cell: ProtoCell,
    environment: Environment,
    substep: int = 0,
) -> SensoryInputs:
    """Construct a complete neural sensory observation."""

    if not cell.is_alive:
        raise ValueError(
            "Dead organisms cannot perceive their environment"
        )

    if type(substep) is not int or substep < 0:
        raise ValueError(
            "substep must be a non-negative integer"
        )

    # Internal physiological measurements.
    internal = internal_senses(cell, environment)

    # External environmental measurements.
    external = external_senses(cell, environment)

    # Independent deterministic sensory randomness.
    rng = np.random.default_rng(
        [
            environment.config.seed,
            401,
            cell.cell_id,
            environment.tick,
            substep,
        ]
    )

    # Apply noise to nutrient and moisture observations.
    resources = apply_sensory_noise(
        external[:4],
        cell.phenotype.sensory_accuracy,
        rng,
    )

    # Preserve accurate terrain accessibility.
    accessibility = external[4:]

    return SensoryInputs(
        *internal,
        *resources,
        *accessibility,
    )