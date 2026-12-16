from abc import ABC, abstractmethod
from typing import Protocol

from death_labyrinth.audio import Track
from death_labyrinth.renderer import CALM
lazy from death_labyrinth.audio import Audio
lazy from death_labyrinth.character import Character, Fight
lazy from death_labyrinth.renderer import Mood, Renderer
lazy from death_labyrinth.settings import Settings
lazy from death_labyrinth.steam import Achievement
lazy from death_labyrinth.text import TextRenderer


class SceneHost(Protocol):
    @property
    def renderer(self) -> Renderer: ...

    @property
    def text(self) -> TextRenderer: ...

    @property
    def settings(self) -> Settings: ...

    @property
    def character(self) -> Character: ...

    @property
    def audio(self) -> Audio: ...

    @property
    def achievements(self) -> frozenset[Achievement]: ...

    def open_achievements(self) -> None: ...

    def reset_achievements(self) -> None: ...

    def open_menu(self) -> None: ...

    def open_settings(self) -> None: ...

    def update_settings(self, settings: Settings) -> None: ...

    def start_story(self, page: int | None = None) -> None: ...

    def continue_story(self) -> None: ...

    def visit(self, number: int, items: tuple[str, ...]) -> None: ...

    def strike(self, fight: Fight) -> Fight: ...

    def achieve(self, achievement: Achievement) -> None: ...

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

    def mood(self) -> Mood:  # ruff: ignore[unused-self]
        return CALM

    def track(self) -> Track | None:  # ruff: ignore[unused-self]
        return Track.MENU
