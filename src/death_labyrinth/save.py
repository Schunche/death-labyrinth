import json
from dataclasses import dataclass
from typing import cast
lazy from pathlib import Path

from death_labyrinth.character import Character, Roll, Stats
from death_labyrinth.paths import SAVE_PATH

type Json = dict[str, object]


@dataclass(frozen=True)
class Save:
    page: int
    character: Character


class SaveError(ValueError):
    pass


def _int(value: object) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        msg = f"expected an integer, got {value!r}"
        raise SaveError(msg)
    return value


def _list(value: object) -> list[object]:
    if not isinstance(value, list):
        msg = f"expected a list, got {value!r}"
        raise SaveError(msg)
    return cast("list[object]", value)


def _dict(value: object) -> Json:
    if not isinstance(value, dict):
        msg = f"expected an object, got {value!r}"
        raise SaveError(msg)
    return cast("Json", value)


def _str(value: object) -> str:
    if not isinstance(value, str):
        msg = f"expected a string, got {value!r}"
        raise SaveError(msg)
    return value


def _stats(value: object) -> Stats:
    data = _dict(value)
    return Stats(
        skill=_int(data.get("skill")),
        stamina=_int(data.get("stamina")),
        luck=_int(data.get("luck")),
    )


def _roll(value: object) -> Roll:
    data = _dict(value)
    dice = tuple(_int(die) for die in _list(data.get("dice")))
    return Roll(dice, _int(data.get("bonus")))


def _character(value: object) -> Character:
    data = _dict(value)
    rolls = tuple(_roll(roll) for roll in _list(data.get("rolls")))
    if len(rolls) != len(("skill", "stamina", "luck")):
        msg = f"expected three rolls, got {len(rolls)}"
        raise SaveError(msg)
    skill, stamina, luck = rolls
    return Character(
        initial=_stats(data.get("initial")),
        current=_stats(data.get("current")),
        rolls=(skill, stamina, luck),
        items=tuple(_str(item) for item in _list(data.get("items"))),
        visited=frozenset(_int(page) for page in _list(data.get("visited"))),
    )


def _stats_json(stats: Stats) -> Json:
    return {"skill": stats.skill, "stamina": stats.stamina, "luck": stats.luck}


def _character_json(character: Character) -> Json:
    return {
        "initial": _stats_json(character.initial),
        "current": _stats_json(character.current),
        "rolls": [
            {"dice": list(roll.dice), "bonus": roll.bonus}
            for roll in character.rolls
        ],
        "items": list(character.items),
        "visited": sorted(character.visited),
    }


def has_save(path: Path = SAVE_PATH) -> bool:
    return load_game(path) is not None


def load_game(path: Path = SAVE_PATH) -> Save | None:
    try:
        data = _dict(
            cast("object", json.loads(path.read_text(encoding="utf-8"))),
        )
        return Save(_int(data.get("page")), _character(data.get("character")))
    except OSError, ValueError:
        return None


def save_game(save: Save, path: Path = SAVE_PATH) -> None:
    data: Json = {
        "page": save.page,
        "character": _character_json(save.character),
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    _ = path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def delete_save(path: Path = SAVE_PATH) -> None:
    path.unlink(missing_ok=True)
