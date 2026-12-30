from dataclasses import dataclass
from aether.organisms.genome import Genome, G0
from aether.organisms.phenotype import Phenotype, express_genome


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

    # Genetics
    genome: Genome = G0

    @property
    def phenotype(self) -> Phenotype:
        return express_genome(self.genome)

    @property
    def is_alive(self) -> bool:
        return self.health > 0

    @property
    def radius(self) -> float:
        return self.diameter / 2

    @property
    def position(self) -> tuple[float, float]:
        return self.x, self.y