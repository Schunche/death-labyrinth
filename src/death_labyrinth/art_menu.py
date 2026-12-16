from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import override

import pygame
lazy import moderngl

from death_labyrinth.audio import Sound
from death_labyrinth.constants import (
    MENU_FONT_SIZE,
    MENU_MARKER,
    MENU_MARKER_GAP,
    MENU_TEXT_COLOR,
    MENU_TITLE_MAX_WIDTH,
)
from death_labyrinth.layout import fit
from death_labyrinth.paths import MENU_IMAGE
from death_labyrinth.scene import Scene
from death_labyrinth.themes import menu_palette
from death_labyrinth.vendor.glfw import (
    BACK_KEYS,
    CONFIRM_KEYS,
    DOWN_KEYS,
    LEFT_KEYS,
    RIGHT_KEYS,
    UP_KEYS,
)
lazy from death_labyrinth.constants import RGB, Color
lazy from death_labyrinth.layout import Placement, Rect
lazy from death_labyrinth.scene import SceneHost
lazy from death_labyrinth.themes import MenuPalette


@dataclass(frozen=True)
class Item:
    label: str
    enabled: bool = True


@dataclass(frozen=True)
class MenuLayout:
    title: str
    title_center: tuple[float, float]
    title_cap_height: float
    item_x: float
    item_cap_height: float
    rows: tuple[float, ...]


class ArtMenuScene(Scene, ABC):
    def __init__(self, game: SceneHost, layout: MenuLayout) -> None:
        super().__init__(game)
        self.layout: MenuLayout = layout
        art = pygame.image.load(MENU_IMAGE)
        self.art_size: tuple[int, int] = art.get_size()
        corner = art.get_at((0, 0))
        self.background: Color = (
            corner.r / 255, corner.g / 255, corner.b / 255, 1.0,
        )
        self.art: moderngl.Texture = self.renderer.texture_from_surface(
            art, nearest=True,
        )
        self.selected: int = 0
        self.labels: dict[tuple[str, RGB, RGB, int], moderngl.Texture] = {}
        self.hit_rects: list[Rect] = []
        cap = self.text.render_label(
            "H", MENU_FONT_SIZE, MENU_TEXT_COLOR,
        ).get_height()
        title_width = self.text.render_label(
            layout.title, MENU_FONT_SIZE, MENU_TEXT_COLOR,
        ).get_width()
        self.title_scale: int = max(
            min(
                round(layout.title_cap_height / cap),
                (MENU_TITLE_MAX_WIDTH - 2) // title_width,
            ),
            1,
        )
        self.item_scale: int = max(round(layout.item_cap_height / cap), 1)
        marker = self.text.render_label(
            MENU_MARKER,
            MENU_FONT_SIZE,
            MENU_TEXT_COLOR,
            self.palette.outline,
            self.item_scale,
        )
        self.marker_width: int = marker.get_width() + MENU_MARKER_GAP

    @abstractmethod
    def items(self) -> list[Item]: ...

    @abstractmethod
    def activate(self) -> None: ...

    @abstractmethod
    def adjust(self, step: int) -> None: ...

    @abstractmethod
    def back(self) -> None: ...

    @property
    def palette(self) -> MenuPalette:
        return menu_palette(self.game.settings)

    def label(
        self, text: str, color: RGB, pixel_scale: int,
    ) -> moderngl.Texture:
        outline = self.palette.outline
        key = (text, color, outline, pixel_scale)
        if key not in self.labels:
            surface = self.text.render_label(
                text, MENU_FONT_SIZE, color, outline, pixel_scale,
            )
            self.labels[key] = self.renderer.texture_from_surface(
                surface, nearest=True,
            )
        return self.labels[key]

    def move(self, step: int) -> None:
        items = self.items()
        index = self.selected
        for _ in items:
            index = (index + step) % len(items)
            if items[index].enabled:
                if index != self.selected:
                    self.game.audio.play(Sound.MOVE)
                self.selected = index
                return

    @override
    def key(self, key: int, mods: int) -> None:
        if key in UP_KEYS:
            self.move(-1)
        elif key in DOWN_KEYS:
            self.move(1)
        elif key in LEFT_KEYS:
            self.game.audio.play(Sound.SELECT)
            self.adjust(-1)
        elif key in RIGHT_KEYS:
            self.game.audio.play(Sound.SELECT)
            self.adjust(1)
        elif key in CONFIRM_KEYS:
            self.game.audio.play(Sound.SELECT)
            self.activate()
        elif key in BACK_KEYS:
            self.game.audio.play(Sound.BACK)
            self.back()

    @override
    def scroll(self, dy: float) -> None:
        pass

    def item_at(self, x: float, y: float) -> int | None:
        items = self.items()
        for index, (rx, ry, rw, rh) in enumerate(self.hit_rects):
            inside = rx <= x < rx + rw and ry <= y < ry + rh
            if inside and items[index].enabled:
                return index
        return None

    @override
    def mouse_move(self, x: float, y: float) -> None:
        index = self.item_at(x, y)
        if index is not None and index != self.selected:
            self.game.audio.play(Sound.MOVE)
            self.selected = index

    @override
    def click(self, x: float, y: float) -> None:
        index = self.item_at(x, y)
        if index is not None:
            self.game.audio.play(Sound.SELECT)
            self.selected = index
            self.activate()

    def item_color(self, index: int, item: Item) -> RGB:
        if not item.enabled:
            return self.palette.disabled
        if index == self.selected:
            return self.palette.selected
        return self.palette.text

    def draw_centered(
        self,
        texture: moderngl.Texture,
        x: float,
        center_y: float,
        scale: float,
    ) -> None:
        w, h = texture.width * scale, texture.height * scale
        self.renderer.draw_texture(texture, (x, center_y - h / 2, w, h))

    def draw_title(self, placement: Placement) -> None:
        ox, oy, scale = placement
        title = self.label(
            self.layout.title, self.palette.text, self.title_scale,
        )
        cx, cy = self.layout.title_center
        x = ox + cx * scale - title.width * scale / 2
        self.draw_centered(title, x, oy + cy * scale, scale)

    def draw_item(self, index: int, item: Item, placement: Placement) -> Rect:
        ox, oy, scale = placement
        rows = self.layout.rows
        center_y = oy + rows[index] * scale
        x = ox + self.layout.item_x * scale
        texture = self.label(
            item.label, self.item_color(index, item), self.item_scale,
        )
        self.draw_centered(texture, x, center_y, scale)
        left = x - self.marker_width * scale
        if index == self.selected:
            marker = self.label(
                MENU_MARKER, self.palette.selected, self.item_scale,
            )
            self.draw_centered(marker, left, center_y, scale)
        row_h = (rows[1] - rows[0]) * scale
        right = ox + self.art_size[0] * scale
        return (left, center_y - row_h / 2, right - left, row_h)

    @override
    def draw(self, width: int, height: int) -> None:
        self.renderer.clear(self.background)
        aw, ah = self.art_size
        placement = fit((aw, ah), (0, 0, width, height))
        ox, oy, scale = placement
        self.renderer.draw_art(
            self.art,
            (ox, oy, aw * scale, ah * scale),
            living=not self.game.settings.high_contrast,
        )
        self.draw_title(placement)
        self.hit_rects = [
            self.draw_item(index, item, placement)
            for index, item in enumerate(self.items())
        ]

    @override
    def release(self) -> None:
        self.art.release()
        for texture in self.labels.values():
            texture.release()
