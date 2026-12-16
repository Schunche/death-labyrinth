from dataclasses import replace
from typing import final, override
lazy from collections.abc import Callable

from death_labyrinth.art_menu import ArtMenuScene, Item, MenuLayout
from death_labyrinth.constants import (
    MENU_TITLE_CAP_HEIGHT,
    SETTINGS_ITEM_CAP_HEIGHT,
    SETTINGS_ITEM_X,
    SETTINGS_ROW_STEP,
    SETTINGS_ROW_TOP,
    SETTINGS_TITLE,
    SETTINGS_TITLE_CENTER,
)
lazy from death_labyrinth.scene import SceneHost
lazy from death_labyrinth.settings import Settings

ROWS = (
    "THEME",
    "HIGH CONTRAST",
    "FULLSCREEN",
    "TEXT SIZE",
    "VSYNC",
    "TEXT SPEED",
    "MUSIC",
    "SOUND",
)
BACK = "BACK"
LAYOUT = MenuLayout(
    title=SETTINGS_TITLE,
    title_center=SETTINGS_TITLE_CENTER,
    title_cap_height=MENU_TITLE_CAP_HEIGHT,
    item_x=SETTINGS_ITEM_X,
    item_cap_height=SETTINGS_ITEM_CAP_HEIGHT,
    rows=tuple(
        SETTINGS_ROW_TOP + index * SETTINGS_ROW_STEP
        for index in range(len(ROWS) + 1)
    ),
)


def on_off(*, value: bool) -> str:
    return "ON" if value else "OFF"


def values(settings: Settings) -> tuple[str, ...]:
    return (
        settings.theme.name,
        on_off(value=settings.high_contrast),
        on_off(value=settings.fullscreen),
        settings.text_size.name,
        on_off(value=settings.vsync),
        settings.text_speed.name,
        settings.music_volume.name,
        settings.sound_volume.name,
    )


CHANGES: tuple[Callable[[Settings, int], Settings], ...] = (
    lambda settings, step: replace(settings, theme=settings.theme.step(step)),
    lambda settings, _: replace(
        settings, high_contrast=not settings.high_contrast,
    ),
    lambda settings, _: replace(settings, fullscreen=not settings.fullscreen),
    lambda settings, step: replace(
        settings, text_size=settings.text_size.step(step),
    ),
    lambda settings, _: replace(settings, vsync=not settings.vsync),
    lambda settings, step: replace(
        settings, text_speed=settings.text_speed.step(step),
    ),
    lambda settings, step: replace(
        settings, music_volume=settings.music_volume.step(step),
    ),
    lambda settings, step: replace(
        settings, sound_volume=settings.sound_volume.step(step),
    ),
)


@final
class SettingsScene(ArtMenuScene):
    def __init__(self, game: SceneHost) -> None:
        super().__init__(game, LAYOUT)

    @override
    def items(self) -> list[Item]:
        rows = [
            Item(f"{name}  {value}")
            for name, value in zip(
                ROWS, values(self.game.settings), strict=True,
            )
        ]
        return [*rows, Item(BACK)]

    @override
    def adjust(self, step: int) -> None:
        if self.selected < len(CHANGES):
            change = CHANGES[self.selected]
            self.game.update_settings(change(self.game.settings, step))

    @override
    def activate(self) -> None:
        if self.selected == len(ROWS):
            self.back()
        else:
            self.adjust(1)

    @override
    def back(self) -> None:
        self.game.open_menu()
