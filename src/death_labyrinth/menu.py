from typing import final, override

from death_labyrinth.art_menu import ArtMenuScene, Item, MenuLayout
from death_labyrinth.constants import (
    MENU_ITEM_CAP_HEIGHT,
    MENU_ITEM_ROWS,
    MENU_ITEM_X,
    MENU_TITLE,
    MENU_TITLE_CAP_HEIGHT,
    MENU_TITLE_CENTER,
)
from death_labyrinth.save import has_save
lazy from death_labyrinth.scene import SceneHost

LAYOUT = MenuLayout(
    title=MENU_TITLE,
    title_center=MENU_TITLE_CENTER,
    title_cap_height=MENU_TITLE_CAP_HEIGHT,
    item_x=MENU_ITEM_X,
    item_cap_height=MENU_ITEM_CAP_HEIGHT,
    rows=MENU_ITEM_ROWS,
)
START = "START"
LOAD_GAME = "LOAD GAME"
NO_SAVE = "NO SAVED GAME"
ACHIEVEMENTS = "ACHIEVEMENTS"
SETTINGS = "SETTINGS"
QUIT = "QUIT"


@final
class MenuScene(ArtMenuScene):
    def __init__(self, game: SceneHost) -> None:
        self.saved = has_save()
        super().__init__(game, LAYOUT)

    @override
    def items(self) -> list[Item]:
        load = Item(LOAD_GAME) if self.saved else Item(NO_SAVE, enabled=False)
        return [
            Item(START), load, Item(ACHIEVEMENTS), Item(SETTINGS), Item(QUIT),
        ]

    @override
    def activate(self) -> None:
        item = self.items()[self.selected]
        if not item.enabled:
            return
        if item.label == START:
            self.game.start_story()
        elif item.label == LOAD_GAME:
            self.game.continue_story()
        elif item.label == ACHIEVEMENTS:
            self.game.open_achievements()
        elif item.label == SETTINGS:
            self.game.open_settings()
        elif item.label == QUIT:
            self.game.quit()

    @override
    def adjust(self, step: int) -> None:
        pass

    @override
    def back(self) -> None:
        self.game.quit()
