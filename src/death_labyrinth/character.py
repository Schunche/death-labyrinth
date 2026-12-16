import random
from dataclasses import dataclass, replace
from typing import Self

from death_labyrinth.constants import (
    ATTACK_DAMAGE,
    ATTACK_DICE,
    DIE_SIDES,
    LUCK_BONUS,
    LUCK_DICE,
    SKILL_BONUS,
    SKILL_DICE,
    STAMINA_BONUS,
    STAMINA_DICE,
)


@dataclass(frozen=True)
class Roll:
    dice: tuple[int, ...]
    bonus: int

    @property
    def total(self) -> int:
        return sum(self.dice) + self.bonus


@dataclass(frozen=True)
class Stats:
    skill: int
    stamina: int
    luck: int


@dataclass(frozen=True)
class Enemy:
    name: str
    skill: int
    stamina: int


@dataclass(frozen=True)
class Character:
    initial: Stats
    current: Stats
    rolls: tuple[Roll, Roll, Roll]
    items: tuple[str, ...] = ()
    visited: frozenset[int] = frozenset()

    def visit(self, number: int, items: tuple[str, ...]) -> Self:
        if number in self.visited:
            return self
        return replace(
            self,
            items=(*self.items, *items),
            visited=self.visited | {number},
        )

    def hurt(self, damage: int) -> Self:
        stamina = max(self.current.stamina - damage, 0)
        return replace(self, current=replace(self.current, stamina=stamina))

    @property
    def dead(self) -> bool:
        return self.current.stamina <= 0


@dataclass(frozen=True)
class Round:
    player: Roll
    enemy: Roll
    player_stamina: int
    enemy_stamina: int

    @property
    def player_damage(self) -> int:
        return ATTACK_DAMAGE if self.enemy.total > self.player.total else 0

    @property
    def enemy_damage(self) -> int:
        return ATTACK_DAMAGE if self.player.total > self.enemy.total else 0


@dataclass(frozen=True)
class Fight:
    enemy: Enemy
    luck: int
    stamina: int
    rounds: tuple[Round, ...] = ()

    @property
    def won(self) -> bool:
        return self.stamina <= 0

    def strike(
        self, character: Character, rng: random.Random | None = None,
    ) -> tuple[Self, Character]:
        attack = Round(
            player=roll(ATTACK_DICE, character.current.skill, rng),
            enemy=roll(ATTACK_DICE, self.enemy.skill, rng),
            player_stamina=character.current.stamina,
            enemy_stamina=self.stamina,
        )
        fight = replace(
            self,
            stamina=max(self.stamina - attack.enemy_damage, 0),
            rounds=(*self.rounds, attack),
        )
        return fight, character.hurt(attack.player_damage)


def roll(count: int, bonus: int, rng: random.Random | None = None) -> Roll:
    dice = random.SystemRandom() if rng is None else rng
    return Roll(
        tuple(dice.randint(1, DIE_SIDES) for _ in range(count)), bonus,
    )


def roll_dice(rng: random.Random, count: int) -> int:
    return sum(roll(count, 0, rng).dice)


def roll_luck(rng: random.Random | None = None) -> int:
    return roll(LUCK_DICE, LUCK_BONUS, rng).total


def start_fight(enemy: Enemy, rng: random.Random | None = None) -> Fight:
    return Fight(enemy=enemy, luck=roll_luck(rng), stamina=enemy.stamina)


def roll_character(
    rng: random.Random | None = None, items: tuple[str, ...] = (),
) -> Character:
    skill = roll(SKILL_DICE, SKILL_BONUS, rng)
    stamina = roll(STAMINA_DICE, STAMINA_BONUS, rng)
    luck = roll(LUCK_DICE, LUCK_BONUS, rng)
    stats = Stats(skill=skill.total, stamina=stamina.total, luck=luck.total)
    return Character(
        initial=stats,
        current=stats,
        rolls=(skill, stamina, luck),
        items=items,
    )
