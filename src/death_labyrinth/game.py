from typing import final

from death_labyrinth.constants import (
    WINDOW_HEIGHT,
    WINDOW_TITLE,
    WINDOW_WIDTH,
)
from death_labyrinth.menu import MenuScene
from death_labyrinth.renderer import Renderer
from death_labyrinth.settings import (
    Settings,
    load_settings,
    save_settings,
)
from death_labyrinth.settings_scene import SettingsScene
from death_labyrinth.story import StoryScene
from death_labyrinth.text import TextRenderer
from death_labyrinth.vendor.glfw import PRESSED_ACTIONS
from death_labyrinth.window import Window
lazy from death_labyrinth.scene import Scene


@final
class Game:
    def __init__(self) -> None:
        self.window = Window(WINDOW_TITLE, WINDOW_WIDTH, WINDOW_HEIGHT)
        self.renderer = Renderer()
        self.text = TextRenderer()
        self.settings = load_settings()
        self.window.set_fullscreen(enabled=self.settings.fullscreen)
        self.window.set_vsync(enabled=self.settings.vsync)
        self.window.on_key = self.handle_key
        self.window.on_scroll = self.handle_scroll
        self.window.on_mouse_move = self.handle_mouse_move
        self.window.on_click = self.handle_click
        self.scene: Scene = MenuScene(self)

    def switch(self, scene: Scene) -> None:
        self.scene.release()
        self.scene = scene

    def open_menu(self) -> None:
        self.switch(MenuScene(self))

    def start_story(self, page: int | None = None) -> None:
        self.switch(StoryScene(self, page))

    def open_settings(self) -> None:
        self.switch(SettingsScene(self))

    def update_settings(self, settings: Settings) -> None:
        previous, self.settings = self.settings, settings
        save_settings(settings)
        if settings.fullscreen != previous.fullscreen:
            self.window.set_fullscreen(enabled=settings.fullscreen)
        if settings.vsync != previous.vsync:
            self.window.set_vsync(enabled=settings.vsync)

    def quit(self) -> None:
        self.window.close()

    def handle_key(self, key: int, action: int, mods: int) -> None:
        if action in PRESSED_ACTIONS:
            self.scene.key(key, mods)

    def handle_scroll(self, _dx: float, dy: float) -> None:
        self.scene.scroll(dy)

    def handle_mouse_move(self, x: float, y: float) -> None:
        self.scene.mouse_move(x, y)

    def handle_click(self, x: float, y: float) -> None:
        self.scene.click(x, y)

    def frame(self) -> None:
        width, height = self.window.size
        if width <= 0 or height <= 0:
            return
        self.renderer.set_viewport(width, height)
        self.scene.draw(width, height)

    def run(self) -> None:
        try:
            while not self.window.should_close:
                self.window.poll()
                self.frame()
                self.window.swap()
        finally:
            self.window.destroy()
