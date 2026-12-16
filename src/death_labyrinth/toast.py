import time
from typing import final

lazy import moderngl

from death_labyrinth.constants import (
    MENU_FONT_SIZE,
    MENU_OUTLINE_COLOR,
    TOAST_COLOR,
    TOAST_HEADER,
    TOAST_HEADER_COLOR,
    TOAST_SLIDE_TIME,
    TOAST_TIME,
)
from death_labyrinth.fx import clamp, ease_out
lazy from death_labyrinth.renderer import Renderer
lazy from death_labyrinth.text import TextRenderer

TOAST_SCALE = 2
TOAST_PAD = 16
TOAST_GAP = 6
TOAST_MARGIN = 16
TOAST_BAR = 4
TOAST_BACKGROUND = (0.06, 0.04, 0.03, 1.0)
TOAST_ACCENT = (1.0, 0.8, 0.31, 1.0)


@final
class Toast:
    def __init__(self, renderer: Renderer, text: TextRenderer) -> None:
        self.renderer = renderer
        self.text = text
        self.queue: list[str] = []
        self.header: moderngl.Texture = self._label(
            TOAST_HEADER, TOAST_HEADER_COLOR,
        )
        self.label: moderngl.Texture | None = None
        self.shown_at = 0.0

    def _label(
        self, text: str, color: tuple[int, int, int],
    ) -> moderngl.Texture:
        surface = self.text.render_label(
            text, MENU_FONT_SIZE, color, MENU_OUTLINE_COLOR, TOAST_SCALE,
        )
        return self.renderer.texture_from_surface(surface, nearest=True)

    def show(self, name: str) -> None:
        self.queue.append(name)

    def _current(self) -> float | None:
        now = time.monotonic()
        if self.label is not None and now - self.shown_at >= TOAST_TIME:
            self.label.release()
            self.label = None
        if self.label is None:
            if not self.queue:
                return None
            self.label = self._label(self.queue.pop(0), TOAST_COLOR)
            self.shown_at = now
        return now - self.shown_at

    def draw(self, width: int) -> None:
        age = self._current()
        if age is None or self.label is None:
            return
        slide = min(
            ease_out(age / TOAST_SLIDE_TIME),
            ease_out((TOAST_TIME - age) / TOAST_SLIDE_TIME),
        )
        header, label = self.header, self.label
        box_w = max(header.width, label.width) + 2 * TOAST_PAD + TOAST_BAR
        box_h = header.height + label.height + 2 * TOAST_PAD + TOAST_GAP
        x = width - TOAST_MARGIN - box_w
        y = TOAST_MARGIN - (box_h + TOAST_MARGIN) * (1 - clamp(slide))
        self.renderer.draw_rect(TOAST_BACKGROUND, (x, y, box_w, box_h))
        self.renderer.draw_rect(TOAST_ACCENT, (x, y, TOAST_BAR, box_h))
        left = x + TOAST_BAR + TOAST_PAD
        self.renderer.draw_texture(
            header, (left, y + TOAST_PAD, header.width, header.height),
        )
        self.renderer.draw_texture(
            label,
            (
                left,
                y + TOAST_PAD + header.height + TOAST_GAP,
                label.width,
                label.height,
            ),
        )

    def release(self) -> None:
        self.header.release()
        if self.label is not None:
            self.label.release()
