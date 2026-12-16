from dataclasses import dataclass

from death_labyrinth.constants import (
    MENU_DISABLED_COLOR,
    MENU_OUTLINE_COLOR,
    MENU_TEXT_COLOR,
    RGB,
    SELECTED_COLOR,
    Color,
)
from death_labyrinth.settings import Settings, Theme


@dataclass(frozen=True)
class StoryPalette:
    background: Color
    panel: Color
    divider: Color
    text: RGB
    choice: RGB
    selected: RGB
    skill: RGB = (120, 180, 255)
    stamina: RGB = (240, 96, 80)
    luck: RGB = (120, 220, 130)
    gold: RGB = (255, 204, 80)
    good: RGB = (140, 230, 120)
    bad: RGB = (255, 90, 70)
    muted: RGB = (150, 135, 115)
    enemy: RGB = (255, 140, 80)


@dataclass(frozen=True)
class MenuPalette:
    text: RGB
    selected: RGB
    disabled: RGB
    outline: RGB


STORY_PALETTES: dict[Theme, StoryPalette] = {
    Theme.DUNGEON: StoryPalette(
        background=(0.10, 0.07, 0.06, 1.0),
        panel=(0.13, 0.10, 0.08, 1.0),
        divider=(0.36, 0.25, 0.16, 1.0),
        text=(232, 218, 188),
        choice=(190, 172, 140),
        selected=SELECTED_COLOR,
    ),
    Theme.PARCHMENT: StoryPalette(
        background=(0.80, 0.72, 0.56, 1.0),
        panel=(0.93, 0.88, 0.76, 1.0),
        divider=(0.55, 0.42, 0.28, 1.0),
        text=(52, 36, 24),
        choice=(96, 72, 50),
        selected=(150, 60, 20),
        skill=(30, 80, 170),
        stamina=(170, 30, 20),
        luck=(30, 120, 40),
        gold=(150, 100, 0),
        good=(30, 120, 30),
        bad=(180, 30, 20),
        muted=(120, 100, 80),
        enemy=(160, 60, 10),
    ),
    Theme.NIGHT: StoryPalette(
        background=(0.05, 0.06, 0.09, 1.0),
        panel=(0.08, 0.10, 0.14, 1.0),
        divider=(0.25, 0.30, 0.40, 1.0),
        text=(200, 208, 220),
        choice=(140, 152, 170),
        selected=(130, 190, 255),
    ),
    Theme.BLOOD: StoryPalette(
        background=(0.05, 0.01, 0.01, 1.0),
        panel=(0.12, 0.02, 0.03, 1.0),
        divider=(0.45, 0.06, 0.08, 1.0),
        text=(232, 222, 206),
        choice=(190, 150, 140),
        selected=(255, 90, 80),
    ),
}
HIGH_CONTRAST_STORY = StoryPalette(
    background=(0.0, 0.0, 0.0, 1.0),
    panel=(0.0, 0.0, 0.0, 1.0),
    divider=(1.0, 1.0, 1.0, 1.0),
    text=(255, 255, 255),
    choice=(255, 255, 255),
    selected=(255, 255, 0),
    skill=(0, 255, 255),
    stamina=(255, 80, 80),
    luck=(0, 255, 0),
    gold=(255, 255, 0),
    good=(0, 255, 0),
    bad=(255, 80, 80),
    muted=(200, 200, 200),
    enemy=(255, 160, 0),
)

MENU_PALETTE = MenuPalette(
    text=MENU_TEXT_COLOR,
    selected=SELECTED_COLOR,
    disabled=MENU_DISABLED_COLOR,
    outline=MENU_OUTLINE_COLOR,
)
HIGH_CONTRAST_MENU = MenuPalette(
    text=(255, 255, 255),
    selected=(255, 255, 0),
    disabled=(190, 190, 190),
    outline=(0, 0, 0),
)


def story_palette(settings: Settings) -> StoryPalette:
    if settings.high_contrast:
        return HIGH_CONTRAST_STORY
    return STORY_PALETTES[settings.theme]


def menu_palette(settings: Settings) -> MenuPalette:
    return HIGH_CONTRAST_MENU if settings.high_contrast else MENU_PALETTE
