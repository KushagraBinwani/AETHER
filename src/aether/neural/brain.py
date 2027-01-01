"""Feedforward neural computation for AETHER organisms."""

from dataclasses import dataclass

import numpy as np

from .neural_genome import (
    INPUT_COUNT,
    NeuralGenome,
)

from .senses import SensoryInputs

@dataclass(frozen=True, slots=True)
class NeuralDecision:
    """Behavioural intentions produced by a neural network."""

    throttle: float
    turn: float
    excretion: float
    nutrient_uptake: float
    repair: float

    def __post_init__(self) -> None:
        for name in (
            "throttle",
            "excretion",
            "nutrient_uptake",
            "repair",
        ):
            value = getattr(self, name)

            if type(value) not in (int, float):
                raise TypeError(
                    f"{name} must be numerical"
                )

            if not 0.0 <= value <= 1.0:
                raise ValueError(
                    f"{name} must be between 0 and 1"
                )

        if type(self.turn) not in (int, float):
            raise TypeError("turn must be numerical")

        if not -1.0 <= self.turn <= 1.0:
            raise ValueError(
                "turn must be between -1 and 1"
            )

@dataclass(frozen=True, slots=True)
class NeuralActivity:
    """Snapshot of one neural forward pass."""

    inputs: tuple[float, ...]
    hidden: tuple[float, ...]
    raw_outputs: tuple[float, ...]
    decision: NeuralDecision

def sigmoid(value: float) -> float:
    """Return a numerically stable sigmoid activation."""

    if value >= 0.0:
        return float(
            1.0 / (1.0 + np.exp(-value))
        )

    exponential = np.exp(value)

    return float(
        exponential / (1.0 + exponential)
    )

class Brain:
    """Fixed-topology feedforward neural controller."""

    __slots__ = (
        "_genome",
        "_w1",
        "_b1",
        "_w2",
        "_b2",
    )

    def __init__(self, genome: NeuralGenome) -> None:

        if not isinstance(genome, NeuralGenome):
            raise TypeError(
                "Brain requires a NeuralGenome"
            )

        self._genome = genome

        self._w1, self._b1, self._w2, self._b2 = (
            genome.as_matrices()
        )

        for matrix in (
            self._w1,
            self._b1,
            self._w2,
            self._b2,
        ):
            matrix.setflags(write=False)

    @property
    def genome(self) -> NeuralGenome:
        return self._genome

    def _forward(
        self,
        senses: SensoryInputs,
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:

        inputs = senses.as_array()

        if inputs.shape != (INPUT_COUNT,):
            raise ValueError(
                "Incorrect sensory input dimensions"
            )

        if not np.all(np.isfinite(inputs)):
            raise ValueError(
                "Sensory inputs must be finite"
            )

        if np.any(inputs < 0.0) or np.any(inputs > 1.0):
            raise ValueError(
                "Sensory inputs must be normalized"
            )

        hidden = np.tanh(
            self._w1 @ inputs + self._b1
        )

        raw_outputs = (
            self._w2 @ hidden + self._b2
        )

        return inputs, hidden, raw_outputs

    @staticmethod
    def _decode(
        raw_outputs: np.ndarray,
    ) -> NeuralDecision:

        return NeuralDecision(
            throttle=sigmoid(raw_outputs[0]),
            turn=float(np.tanh(raw_outputs[1])),
            excretion=sigmoid(raw_outputs[2]),
            nutrient_uptake=sigmoid(raw_outputs[3]),
            repair=sigmoid(raw_outputs[4]),
        )

    def decide(
        self,
        senses: SensoryInputs,
    ) -> NeuralDecision:

        _, _, raw_outputs = self._forward(senses)

        return self._decode(raw_outputs)

    def observe(
        self,
        senses: SensoryInputs,
    ) -> NeuralActivity:

        inputs, hidden, raw_outputs = self._forward(senses)

        return NeuralActivity(
            inputs=tuple(inputs.tolist()),
            hidden=tuple(hidden.tolist()),
            raw_outputs=tuple(raw_outputs.tolist()),
            decision=self._decode(raw_outputs),
        )
    