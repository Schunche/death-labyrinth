import os
from typing import final

_ = os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import glfw

from death_labyrinth.menu import MenuScene
from death_labyrinth.renderer import Renderer
from death_labyrinth.scene import Scene
from death_labyrinth.story import StoryScene
from death_labyrinth.text import TextRenderer
from death_labyrinth.window import Window


@final
class Game:
    def __init__(self) -> None:
        self.window = Window("Halállabirintus")
        self.renderer = Renderer()
        self.text = TextRenderer()
        self.window.on_key = self.handle_key
        self.window.on_scroll = lambda _dx, dy: self.scene.scroll(dy)
        self.window.on_mouse_move = lambda x, y: self.scene.mouse_move(x, y)
        self.window.on_click = lambda x, y: self.scene.click(x, y)
        self.scene: Scene = MenuScene(self)

    def switch(self, scene: Scene) -> None:
        self.scene.release()
        self.scene = scene

    def open_menu(self) -> None:
        self.switch(MenuScene(self))

    def start_story(self, page: int | None = None) -> None:
        self.switch(StoryScene(self, page))

    def quit(self) -> None:
        self.window.close()

    def handle_key(self, key: int, action: int, mods: int) -> None:
        if action in (glfw.PRESS, glfw.REPEAT):
            self.scene.key(key, mods)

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


def run() -> None:
    Game().run()
