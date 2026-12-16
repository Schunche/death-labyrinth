import time
from typing import final

from death_labyrinth.achievements import load_achievements, save_achievements
from death_labyrinth.achievements_scene import AchievementsScene
from death_labyrinth.audio import Audio, Sound
from death_labyrinth.character import Character, roll_character
from death_labyrinth.constants import (
    DIE_SIDES,
    EXPLORER_PAGES,
    GOLD_ITEM,
    LUCK_BONUS,
    LUCK_DICE,
    WINDOW_HEIGHT,
    WINDOW_TITLE,
    WINDOW_WIDTH,
)
from death_labyrinth.gamepad import Gamepad
from death_labyrinth.menu import MenuScene
from death_labyrinth.page import load_story
from death_labyrinth.renderer import Renderer
from death_labyrinth.save import Save, delete_save, load_game, save_game
from death_labyrinth.settings import (
    VOLUME_LEVELS,
    Settings,
    load_settings,
    save_settings,
)
from death_labyrinth.settings_scene import SettingsScene
from death_labyrinth.steam import ACHIEVEMENT_NAMES, Achievement, Steam
from death_labyrinth.story import StoryScene
from death_labyrinth.text import TextRenderer
from death_labyrinth.toast import Toast
from death_labyrinth.vendor.glfw import PRESS, PRESSED_ACTIONS
from death_labyrinth.window import Window
lazy from death_labyrinth.character import Fight
lazy from death_labyrinth.scene import Scene


@final
class Game:
    def __init__(self) -> None:
        self.window = Window(WINDOW_TITLE, WINDOW_WIDTH, WINDOW_HEIGHT)
        self.gamepad = Gamepad()
        self.steam = Steam()
        self.achievements: frozenset[Achievement] = load_achievements()
        self.renderer = Renderer()
        self.text = TextRenderer()
        self.toast = Toast(self.renderer, self.text)
        self.settings = load_settings()
        self.audio = Audio(*self.volumes(self.settings))
        self.started = time.monotonic()
        self.character: Character = roll_character()
        self.window.set_fullscreen(enabled=self.settings.fullscreen)
        self.window.set_vsync(enabled=self.settings.vsync)
        self.window.on_key = self._handle_key
        self.window.on_scroll = self._handle_scroll
        self.window.on_mouse_move = self._handle_mouse_move
        self.window.on_click = self._handle_click
        self.scene: Scene = MenuScene(self)

    def switch(self, scene: Scene) -> None:
        self.scene.release()
        self.scene = scene

    def open_menu(self) -> None:
        self.switch(MenuScene(self))

    def start_story(self, page: int | None = None) -> None:
        story = load_story()
        self.character = roll_character(items=story.items)
        self.achieve(Achievement.START)
        if self.character.initial.luck == LUCK_DICE * DIE_SIDES + LUCK_BONUS:
            self.achieve(Achievement.LUCKY)
        self.switch(StoryScene(self, story, page))

    def continue_story(self) -> None:
        save = load_game()
        story = load_story()
        if save is None or save.page not in story.pages:
            return
        self.character = save.character
        self.switch(StoryScene(self, story, save.page, animate=False))

    def achieve(self, achievement: Achievement) -> None:
        if achievement not in self.achievements:
            self.achievements |= {achievement}
            save_achievements(self.achievements)
            self.toast.show(ACHIEVEMENT_NAMES[achievement])
            self.audio.play(Sound.COIN)
        self.steam.unlock(achievement)

    def open_achievements(self) -> None:
        self.switch(AchievementsScene(self))

    def reset_achievements(self) -> None:
        self.achievements = frozenset()
        save_achievements(self.achievements)
        self.steam.reset()

    def visit(self, number: int, items: tuple[str, ...]) -> None:
        save_game(Save(number, self.character))
        gold = self.character.items.count(GOLD_ITEM)
        self.character = self.character.visit(number, items)
        if self.character.items.count(GOLD_ITEM) > gold:
            self.achieve(Achievement.GOLD)
        if len(self.character.visited) >= EXPLORER_PAGES:
            self.achieve(Achievement.EXPLORER)

    def strike(self, fight: Fight) -> Fight:
        fight, self.character = fight.strike(self.character)
        if self.character.dead:
            delete_save()
            self.achieve(Achievement.DEATH)
        elif fight.won:
            self.achieve(Achievement.FIRST_BLOOD)
            if not any(attack.player_damage for attack in fight.rounds):
                self.achieve(Achievement.FLAWLESS)
        return fight

    def open_settings(self) -> None:
        self.switch(SettingsScene(self))

    def update_settings(self, settings: Settings) -> None:
        previous, self.settings = self.settings, settings
        save_settings(settings)
        if settings.fullscreen != previous.fullscreen:
            self.window.set_fullscreen(enabled=settings.fullscreen)
        if settings.vsync != previous.vsync:
            self.window.set_vsync(enabled=settings.vsync)
        self.audio.set_volumes(*self.volumes(settings))

    @staticmethod
    def volumes(settings: Settings) -> tuple[float, float]:
        return (
            VOLUME_LEVELS[settings.music_volume],
            VOLUME_LEVELS[settings.sound_volume],
        )

    def quit(self) -> None:
        self.window.close()

    def _handle_key(self, key: int, action: int, mods: int) -> None:
        if action in PRESSED_ACTIONS:
            self.scene.key(key, mods)

    def _handle_scroll(self, _dx: float, dy: float) -> None:
        self.scene.scroll(dy)

    def _handle_mouse_move(self, x: float, y: float) -> None:
        self.scene.mouse_move(x, y)

    def _handle_click(self, x: float, y: float) -> None:
        self.scene.click(x, y)

    def frame(self) -> None:
        width, height = self.window.size
        if width <= 0 or height <= 0:
            return
        now = time.monotonic() - self.started
        self.renderer.begin_frame(width, height, now)
        self.scene.draw(width, height)
        self.toast.draw(width)
        self.audio.music(self.scene.track())
        self.renderer.end_frame(
            now,
            effects=not self.settings.high_contrast,
            mood=self.scene.mood(),
        )

    def _poll_gamepad(self) -> None:
        pad = self.gamepad.poll(time.monotonic())
        for key in pad.keys:
            self._handle_key(key, PRESS, 0)
        if pad.scroll:
            self._handle_scroll(0.0, pad.scroll)

    def run(self) -> None:
        try:
            while not self.window.should_close:
                self.window.poll()
                self._poll_gamepad()
                self.steam.update()
                self.frame()
                self.window.swap()
        finally:
            self.steam.release()
            self.audio.release()
            self.toast.release()
            self.window.destroy()
