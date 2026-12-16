from typing import final, override

from death_labyrinth.art_menu import ArtMenuScene, Item, MenuLayout
from death_labyrinth.constants import (
    ACHIEVEMENT_DONE,
    ACHIEVEMENT_LOCKED,
    ACHIEVEMENTS_ROW_STEP,
    ACHIEVEMENTS_ROW_TOP,
    ACHIEVEMENTS_TITLE,
    MENU_TITLE_CAP_HEIGHT,
    RESET_CONFIRM,
    RESET_LABEL,
    SETTINGS_ITEM_CAP_HEIGHT,
    SETTINGS_ITEM_X,
    SETTINGS_TITLE_CENTER,
)
from death_labyrinth.steam import ACHIEVEMENT_NAMES, Achievement
lazy from death_labyrinth.scene import SceneHost

BACK = "BACK"
RESET_ROW = len(Achievement)
LAYOUT = MenuLayout(
    title=ACHIEVEMENTS_TITLE,
    title_center=SETTINGS_TITLE_CENTER,
    title_cap_height=MENU_TITLE_CAP_HEIGHT,
    item_x=SETTINGS_ITEM_X,
    item_cap_height=SETTINGS_ITEM_CAP_HEIGHT,
    rows=tuple(
        ACHIEVEMENTS_ROW_TOP + index * ACHIEVEMENTS_ROW_STEP
        for index in range(len(Achievement) + 2)
    ),
)


@final
class AchievementsScene(ArtMenuScene):
    def __init__(self, game: SceneHost) -> None:
        super().__init__(game, LAYOUT)
        self.selected = RESET_ROW
        self.confirming = False

    @override
    def items(self) -> list[Item]:
        unlocked = self.game.achievements
        rows = [
            Item(
                f"{ACHIEVEMENT_DONE if achievement in unlocked else ACHIEVEMENT_LOCKED} {ACHIEVEMENT_NAMES[achievement]}",  # ruff: ignore[line-too-long]
                enabled=achievement in unlocked,
            )
            for achievement in Achievement
        ]
        reset = RESET_CONFIRM if self.confirming else RESET_LABEL
        return [*rows, Item(reset), Item(BACK)]

    @override
    def move(self, step: int) -> None:
        self.confirming = False
        super().move(step)

    @override
    def mouse_move(self, x: float, y: float) -> None:
        previous = self.selected
        super().mouse_move(x, y)
        if self.selected != previous:
            self.confirming = False

    @override
    def adjust(self, step: int) -> None:
        pass

    @override
    def activate(self) -> None:
        if self.selected == RESET_ROW:
            if self.confirming:
                self.game.reset_achievements()
            self.confirming = not self.confirming
        elif self.selected == RESET_ROW + 1:
            self.back()

    @override
    def back(self) -> None:
        self.game.open_menu()
