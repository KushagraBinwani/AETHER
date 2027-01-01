from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from aether.organisms.genome import Genome, G0
from aether.organisms.phenotype import Phenotype, express_genome

from aether.neural.neural_genome import NeuralGenome
from aether.neural.founders import FounderProfile

if TYPE_CHECKING:
    from aether.neural.brain import Brain


@dataclass(slots=True)
class Activity:
    """Regulatory memory, explorer state and biological observations."""

    active: bool = False
    event: int = 0
    remaining: float = 0.0
    throttle: float = 0.0
    turn: float = 0.0
    blocked: bool = False
    speed: float = 0.0
    conversion: float = 0.0
    passive_release: float = 0.0
    active_release: float = 0.0
    death: str = ""


@dataclass(slots=True)
class ProtoCell:

    # Identity
    cell_id: int
    generation: int

    # Physical properties
    x: float
    y: float
    orientation: float = 0.0
    diameter: float = 1.0

    # Internal reserves
    energy: float = 50.0
    hydration: float = 80.0
    nutrients: float = 10.0

    # Physiology
    biomass: float = 1.0
    health: float = 100.0
    waste: float = 0.0

    # Lifetime
    age: float = 0.0

    # Biological genetics
    genome: Genome = G0

    # Biological activity
    activity: Activity = field(default_factory=Activity)

    # Neural genetics
    neural_genome: NeuralGenome | None = None
    founder_profile: FounderProfile | None = None

    # Cached operational brain
    _brain: Brain | None = field(
        default=None,
        init=False,
        repr=False,
        compare=False,
    )

    @property
    def phenotype(self) -> Phenotype:
        return express_genome(self.genome)

    @property
    def brain(self) -> Brain:
        """Construct and cache the operational neural network."""

        if self.neural_genome is None:
            raise ValueError(
                f"Cell {self.cell_id} has no neural genome"
            )

        if (
            self._brain is None
            or self._brain.genome is not self.neural_genome
        ):
            from aether.neural.brain import Brain

            self._brain = Brain(self.neural_genome)

        return self._brain

    @property
    def has_brain(self) -> bool:
        return self.neural_genome is not None

    @property
    def is_alive(self) -> bool:
        return self.health > 0

    @property
    def radius(self) -> float:
        return self.diameter / 2

    @property
    def position(self) -> tuple[float, float]:
        return self.x, self.y