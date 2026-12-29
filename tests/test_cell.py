from aether.organisms.cell import ProtoCell


def test_cell_creation():
    cell = ProtoCell(1, 0, 100.0, 200.0)

    assert cell.cell_id == 1
    assert cell.generation == 0
    assert cell.energy == 50.0
    assert cell.health == 100.0


def test_cell_position():
    cell = ProtoCell(1, 0, 100.0, 200.0)

    assert cell.position == (100.0, 200.0)


def test_cell_radius():
    cell = ProtoCell(1, 0, 100.0, 200.0)

    assert cell.radius == 0.5

    cell.diameter = 4.0

    assert cell.radius == 2.0


def test_cell_death():
    cell = ProtoCell(1, 0, 100.0, 200.0)

    cell.health = 0

    assert not cell.is_alive


def test_cell_mutability():
    cell = ProtoCell(1, 0, 100.0, 200.0)

    cell.energy -= 20

    assert cell.energy == 30.0