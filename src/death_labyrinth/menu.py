from dataclasses import dataclass
from typing import final, override

import glfw
import moderngl
import pygame

from death_labyrinth.layout import fit
from death_labyrinth.paths import MENU_IMAGE
from death_labyrinth.renderer import Color
from death_labyrinth.scene import Scene, SceneHost
from death_labyrinth.text import RGB

FONT_SIZE = 16
TITLE = "HALÁLLABIRINTUS"
TITLE_CENTER = (128, 58.5)
TITLE_CAP_HEIGHT = 22
TITLE_MAX_WIDTH = 246
ITEM_X = 133
ITEM_CAP_HEIGHT = 16
ITEM_ROWS = (143.5, 191, 237.5, 284)
MARKER = ">"
MARKER_GAP = 4

WHITE: RGB = (244, 238, 222)
SELECTED: RGB = (255, 204, 96)
DISABLED: RGB = (128, 112, 96)
OUTLINE: RGB = (18, 12, 10)


@dataclass(frozen=True)
class Item:
    label: str
    enabled: bool


@final
class MenuScene(Scene):
    def __init__(self, game: SceneHost) -> None:
        super().__init__(game)
        art = pygame.image.load(MENU_IMAGE)
        self.art_size = art.get_size()
        corner = art.get_at((0, 0))
        self.background: Color = (corner.r / 255, corner.g / 255, corner.b / 255, 1.0)
        self.art = self.renderer.texture_from_surface(art, nearest=True)
        # TODO: enable LOAD GAME and SETTINGS once saving and settings exist
        self.items = [
            Item("START", True),
            Item("LOAD GAME", False),
            Item("SETTINGS", False),
            Item("QUIT", True),
        ]
        self.selected = 0
        self.labels: dict[tuple[str, RGB, int], moderngl.Texture] = {}
        self.hit_rects: list[tuple[float, float, float, float]] = []
        cap = self.text.render_label("H", FONT_SIZE, WHITE).get_height()
        title_width = self.text.render_label(TITLE, FONT_SIZE, WHITE).get_width()
        self.title_scale = max(
            min(round(TITLE_CAP_HEIGHT / cap), (TITLE_MAX_WIDTH - 2) // title_width), 1
        )
        self.item_scale = max(round(ITEM_CAP_HEIGHT / cap), 1)
        marker = self.text.render_label(
            MARKER, FONT_SIZE, WHITE, OUTLINE, self.item_scale
        )
        self.marker_width = marker.get_width() + MARKER_GAP

    def label(self, text: str, color: RGB, pixel_scale: int) -> moderngl.Texture:
        key = (text, color, pixel_scale)
        if key not in self.labels:
            surface = self.text.render_label(
                text, FONT_SIZE, color, OUTLINE, pixel_scale
            )
            self.labels[key] = self.renderer.texture_from_surface(surface, nearest=True)
        return self.labels[key]

    def move(self, step: int) -> None:
        index = self.selected
        for _ in self.items:
            index = (index + step) % len(self.items)
            if self.items[index].enabled:
                self.selected = index
                return

    def activate(self) -> None:
        item = self.items[self.selected]
        if not item.enabled:
            return
        if item.label == "START":
            self.game.start_story()
        elif item.label == "QUIT":
            self.game.quit()

    @override
    def key(self, key: int, mods: int) -> None:
        if key in (glfw.KEY_UP, glfw.KEY_W):
            self.move(-1)
        elif key in (glfw.KEY_DOWN, glfw.KEY_S):
            self.move(1)
        elif key in (glfw.KEY_ENTER, glfw.KEY_KP_ENTER, glfw.KEY_SPACE):
            self.activate()
        elif key == glfw.KEY_ESCAPE:
            self.game.quit()

    @override
    def scroll(self, dy: float) -> None:
        pass

    def item_at(self, x: float, y: float) -> int | None:
        for index, (rx, ry, rw, rh) in enumerate(self.hit_rects):
            if rx <= x < rx + rw and ry <= y < ry + rh and self.items[index].enabled:
                return index
        return None

    @override
    def mouse_move(self, x: float, y: float) -> None:
        index = self.item_at(x, y)
        if index is not None:
            self.selected = index

    @override
    def click(self, x: float, y: float) -> None:
        index = self.item_at(x, y)
        if index is not None:
            self.selected = index
            self.activate()

    @override
    def draw(self, width: int, height: int) -> None:
        self.renderer.clear(self.background)
        aw, ah = self.art_size
        ox, oy, scale = fit(aw, ah, 0, 0, width, height)
        self.renderer.draw_texture(self.art, ox, oy, aw * scale, ah * scale)

        title = self.label(TITLE, WHITE, self.title_scale)
        tw, th = title.width * scale, title.height * scale
        cx, cy = TITLE_CENTER
        self.renderer.draw_texture(
            title, ox + cx * scale - tw / 2, oy + cy * scale - th / 2, tw, th
        )

        row_h = (ITEM_ROWS[1] - ITEM_ROWS[0]) * scale
        self.hit_rects = []
        for index, (item, row) in enumerate(zip(self.items, ITEM_ROWS, strict=True)):
            if not item.enabled:
                color = DISABLED
            elif index == self.selected:
                color = SELECTED
            else:
                color = WHITE
            texture = self.label(item.label, color, self.item_scale)
            lw, lh = texture.width * scale, texture.height * scale
            x = ox + ITEM_X * scale
            self.renderer.draw_texture(texture, x, oy + row * scale - lh / 2, lw, lh)
            left = x - self.marker_width * scale
            self.hit_rects.append(
                (left, oy + row * scale - row_h / 2, ox + aw * scale - left, row_h)
            )
            if index == self.selected:
                marker = self.label(MARKER, SELECTED, self.item_scale)
                mw, mh = marker.width * scale, marker.height * scale
                self.renderer.draw_texture(
                    marker, left, oy + row * scale - mh / 2, mw, mh
                )

    @override
    def release(self) -> None:
        self.art.release()
        for texture in self.labels.values():
            texture.release()
