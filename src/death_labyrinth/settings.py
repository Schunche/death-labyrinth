import json
from dataclasses import dataclass
from enum import StrEnum
from typing import Self, cast
lazy from pathlib import Path

from death_labyrinth.paths import SETTINGS_PATH


class Cycle(StrEnum):
    def step(self, step: int) -> Self:
        members: list[Self] = list(type(self))
        return members[(members.index(self) + step) % len(members)]


class Theme(Cycle):
    DUNGEON = "dungeon"
    PARCHMENT = "parchment"
    NIGHT = "night"
    BLOOD = "blood"


class TextSize(Cycle):
    SMALL = "small"
    MEDIUM = "medium"
    LARGE = "large"


class TextSpeed(Cycle):
    INSTANT = "instant"
    FAST = "fast"
    SLOW = "slow"


class Volume(Cycle):
    OFF = "off"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


TEXT_SIZE_SCALES: dict[TextSize, float] = {
    TextSize.SMALL: 0.85,
    TextSize.MEDIUM: 1.0,
    TextSize.LARGE: 1.25,
}
TEXT_SPEEDS: dict[TextSpeed, float] = {
    TextSpeed.INSTANT: 0.0,
    TextSpeed.FAST: 80.0,
    TextSpeed.SLOW: 40.0,
}
VOLUME_LEVELS: dict[Volume, float] = {
    Volume.OFF: 0.0,
    Volume.LOW: 0.3,
    Volume.MEDIUM: 0.6,
    Volume.HIGH: 1.0,
}


@dataclass(frozen=True)
class Settings:
    theme: Theme = Theme.DUNGEON
    high_contrast: bool = False
    fullscreen: bool = False
    text_size: TextSize = TextSize.MEDIUM
    vsync: bool = True
    text_speed: TextSpeed = TextSpeed.INSTANT
    music_volume: Volume = Volume.MEDIUM
    sound_volume: Volume = Volume.MEDIUM


def _member[E: StrEnum](kind: type[E], value: object, default: E) -> E:
    if not isinstance(value, str):
        return default
    try:
        return kind(value)
    except ValueError:
        return default


def _flag(value: object, *, default: bool) -> bool:
    return value if isinstance(value, bool) else default


def load_settings(path: Path = SETTINGS_PATH) -> Settings:
    defaults = Settings()
    try:
        data = cast("object", json.loads(path.read_text(encoding="utf-8")))
    except OSError, json.JSONDecodeError:
        return defaults
    if not isinstance(data, dict):
        return defaults
    obj = cast("dict[str, object]", data)
    return Settings(
        theme=_member(Theme, obj.get("theme"), defaults.theme),
        high_contrast=_flag(
            obj.get("high_contrast"), default=defaults.high_contrast,
        ),
        fullscreen=_flag(obj.get("fullscreen"), default=defaults.fullscreen),
        text_size=_member(TextSize, obj.get("text_size"), defaults.text_size),
        vsync=_flag(obj.get("vsync"), default=defaults.vsync),
        text_speed=_member(
            TextSpeed, obj.get("text_speed"), defaults.text_speed,
        ),
        music_volume=_member(
            Volume, obj.get("music_volume"), defaults.music_volume,
        ),
        sound_volume=_member(
            Volume, obj.get("sound_volume"), defaults.sound_volume,
        ),
    )


def save_settings(settings: Settings, path: Path = SETTINGS_PATH) -> None:
    data: dict[str, str | bool] = {
        "theme": settings.theme.value,
        "high_contrast": settings.high_contrast,
        "fullscreen": settings.fullscreen,
        "text_size": settings.text_size.value,
        "vsync": settings.vsync,
        "text_speed": settings.text_speed.value,
        "music_volume": settings.music_volume.value,
        "sound_volume": settings.sound_volume.value,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    _ = path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
