lazy from pathlib import Path

import pytest

from death_labyrinth.settings import (
    Settings,
    TextSize,
    TextSpeed,
    Theme,
    Volume,
    load_settings,
    save_settings,
)


def test_missing_file_gives_defaults(tmp_path: Path) -> None:
    assert load_settings(tmp_path / "settings.json") == Settings()


@pytest.mark.parametrize(
    "content",
    [
        "{",
        "[]",
        '{"theme": "neon", "vsync": "yes", "text_size": 3}',
    ],
)
def test_bad_file_gives_defaults(tmp_path: Path, content: str) -> None:
    path = tmp_path / "settings.json"
    _ = path.write_text(content, encoding="utf-8")
    assert load_settings(path) == Settings()


def test_bad_fields_keep_good_ones(tmp_path: Path) -> None:
    path = tmp_path / "settings.json"
    _ = path.write_text(
        '{"theme": "night", "vsync": "no", "fullscreen": true}',
        encoding="utf-8",
    )
    assert load_settings(path) == Settings(theme=Theme.NIGHT, fullscreen=True)


def test_round_trip(tmp_path: Path) -> None:
    path = tmp_path / "local" / "settings.json"
    settings = Settings(
        theme=Theme.BLOOD,
        high_contrast=True,
        fullscreen=True,
        text_size=TextSize.LARGE,
        vsync=False,
        text_speed=TextSpeed.SLOW,
        music_volume=Volume.OFF,
        sound_volume=Volume.HIGH,
    )
    save_settings(settings, path)
    assert load_settings(path) == settings


def test_step_wraps() -> None:
    assert Theme.DUNGEON.step(1) is Theme.PARCHMENT
    assert Theme.DUNGEON.step(-1) is Theme.BLOOD
    assert Theme.BLOOD.step(1) is Theme.DUNGEON
    assert TextSpeed.SLOW.step(1) is TextSpeed.INSTANT
    assert TextSize.SMALL.step(len(TextSize)) is TextSize.SMALL
