import random

from death_labyrinth.character import roll_character, roll_dice

ROLLS = 2000


def test_roll_dice_stays_on_the_dice() -> None:
    rng = random.Random(1)  # ruff: ignore[suspicious-non-cryptographic-random-usage]
    results = {roll_dice(rng, 2) for _ in range(ROLLS)}
    assert results == set(range(2, 13))


def test_roll_character_ranges() -> None:
    rng = random.Random(2)  # ruff: ignore[suspicious-non-cryptographic-random-usage]
    characters = [roll_character(rng) for _ in range(ROLLS)]
    skills = {c.initial.skill for c in characters}
    stamina = {c.initial.stamina for c in characters}
    luck = {c.initial.luck for c in characters}
    assert skills == set(range(7, 13))
    assert stamina == set(range(14, 25))
    assert luck == set(range(7, 13))
    assert all(c.current == c.initial for c in characters)


def test_roll_character_without_rng() -> None:
    character = roll_character()
    assert 7 <= character.initial.skill <= 12
