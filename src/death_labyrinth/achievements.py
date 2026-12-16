import json
from typing import cast
lazy from pathlib import Path

from death_labyrinth.paths import ACHIEVEMENTS_PATH
from death_labyrinth.steam import Achievement


def load_achievements(
    path: Path = ACHIEVEMENTS_PATH,
) -> frozenset[Achievement]:
    try:
        data = cast("object", json.loads(path.read_text(encoding="utf-8")))
    except OSError, ValueError:
        return frozenset()
    if not isinstance(data, list):
        return frozenset()
    names = cast("list[object]", data)
    known = {achievement.value for achievement in Achievement}
    return frozenset(
        Achievement(name)
        for name in names
        if isinstance(name, str) and name in known
    )


def save_achievements(
    achievements: frozenset[Achievement], path: Path = ACHIEVEMENTS_PATH,
) -> None:
    data = sorted(achievement.value for achievement in achievements)
    path.parent.mkdir(parents=True, exist_ok=True)
    _ = path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
