from abc import ABC, abstractmethod
from typing import Protocol

lazy from death_labyrinth.renderer import Renderer
lazy from death_labyrinth.settings import Settings
lazy from death_labyrinth.text import TextRenderer


class SceneHost(Protocol):
    @property
    def renderer(self) -> Renderer: ...

    @property
    def text(self) -> TextRenderer: ...

    @property
    def settings(self) -> Settings: ...

    def open_menu(self) -> None: ...

    def open_settings(self) -> None: ...

    def update_settings(self, settings: Settings) -> None: ...

    def start_story(self, page: int | None = None) -> None: ...

    def quit(self) -> None: ...


class Scene(ABC):
    def __init__(self, game: SceneHost) -> None:
        super().__init__()
        self.game: SceneHost = game
        self.renderer: Renderer = game.renderer
        self.text: TextRenderer = game.text

    @abstractmethod
    def key(self, key: int, mods: int) -> None: ...

    @abstractmethod
    def scroll(self, dy: float) -> None: ...

    @abstractmethod
    def mouse_move(self, x: float, y: float) -> None: ...

    @abstractmethod
    def click(self, x: float, y: float) -> None: ...

    @abstractmethod
    def draw(self, width: int, height: int) -> None: ...

    @abstractmethod
    def release(self) -> None: ...
