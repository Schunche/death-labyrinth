import time
from bisect import bisect_right
from typing import final, override

lazy import moderngl

from death_labyrinth.constants import (
    RGB,
    STORY_MARKER,
    STORY_MAX_FONT_SIZE,
    STORY_MIN_FONT_SIZE,
    STORY_TEXT_LINES,
)
from death_labyrinth.layout import fit
from death_labyrinth.page import Choice, Page, Story, load_story
from death_labyrinth.scene import Scene, SceneHost
from death_labyrinth.settings import TEXT_SIZE_SCALES, TEXT_SPEEDS
from death_labyrinth.text import TextRenderer
from death_labyrinth.themes import story_palette
from death_labyrinth.vendor.glfw import (
    BACK_KEYS,
    CONFIRM_KEYS,
    DOWN_KEYS,
    NUMBER_KEYS,
    UP_KEYS,
)
lazy from death_labyrinth.layout import Rect
lazy from death_labyrinth.themes import StoryPalette

TextureKey = tuple[str, int, int, RGB, int | None]


@final
class StoryScene(Scene):
    def __init__(
        self, game: SceneHost, start_page: int | None = None,
    ) -> None:
        super().__init__(game)
        self.textures: dict[TextureKey, moderngl.Texture] = {}
        self.used: set[TextureKey] = set()
        self.hit_rects: list[Rect] = []
        self.panel: Rect = (0, 0, 0, 0)
        self.scroll_offset = 0.0
        self.max_scroll = 0.0
        self.line_height = 24
        self.reveal_selected = False
        self.story: Story = load_story()
        self.page: Page = self.story.page(
            self.story.start if start_page is None else start_page,
        )
        self.selected = 0
        self.page_started = time.monotonic()
        self.reveal_times = TextRenderer.reveal_times(self.page.text)
        self.revealed = self.speed <= 0
        self.image_texture: moderngl.Texture | None = self._image_for(
            self.page,
        )

    @property
    def palette(self) -> StoryPalette:
        return story_palette(self.game.settings)

    @property
    def speed(self) -> float:
        return TEXT_SPEEDS[self.game.settings.text_speed]

    def _visible_count(self) -> int | None:
        if self.revealed:
            return None
        units = (time.monotonic() - self.page_started) * self.speed
        count = bisect_right(self.reveal_times, units)
        if count < len(self.reveal_times):
            return count
        self.revealed = True
        return None

    def _image_for(self, page: Page) -> moderngl.Texture | None:
        if page.image is None:
            return None
        return self.renderer.texture_from_surface(page.image, nearest=True)

    def set_page(self, number: int) -> None:
        self.page = self.story.page(number)
        if self.image_texture:
            self.image_texture.release()
        self.image_texture = self._image_for(self.page)
        self.selected = 0
        self.scroll_offset = 0.0
        self.page_started = time.monotonic()
        self.reveal_times = TextRenderer.reveal_times(self.page.text)
        self.revealed = self.speed <= 0

    def choose(self, choice: Choice) -> None:
        if choice.target is None:
            self.game.open_menu()
        else:
            self.set_page(choice.target)

    def move(self, step: int) -> None:
        self.selected = (self.selected + step) % len(self.page.choices)
        self.reveal_selected = True

    @override
    def key(self, key: int, mods: int) -> None:
        if key in BACK_KEYS:
            self.game.open_menu()
        elif not self.revealed:
            if key in CONFIRM_KEYS or key in NUMBER_KEYS:
                self.revealed = True
        elif key in UP_KEYS:
            self.move(-1)
        elif key in DOWN_KEYS:
            self.move(1)
        elif key in CONFIRM_KEYS:
            self.choose(self.page.choices[self.selected])
        elif key in NUMBER_KEYS:
            number = NUMBER_KEYS[key]
            if number < len(self.page.choices):
                self.choose(self.page.choices[number])

    @override
    def scroll(self, dy: float) -> None:
        step = dy * self.line_height * 2
        self.scroll_offset = min(
            max(self.scroll_offset - step, 0.0), self.max_scroll,
        )

    def choice_at(self, x: float, y: float) -> int | None:
        px, py, pw, ph = self.panel
        if not (px <= x < px + pw and py <= y < py + ph):
            return None
        for index, (rx, ry, rw, rh) in enumerate(self.hit_rects):
            if rx <= x < rx + rw and ry <= y < ry + rh:
                return index
        return None

    @override
    def mouse_move(self, x: float, y: float) -> None:
        index = self.choice_at(x, y)
        if index is not None:
            self.selected = index

    @override
    def click(self, x: float, y: float) -> None:
        if not self.revealed:
            self.revealed = True
            return
        index = self.choice_at(x, y)
        if index is not None:
            self.choose(self.page.choices[index])

    def texture(
        self,
        text: str,
        width: int,
        size: int,
        color: RGB,
        visible: int | None = None,
    ) -> moderngl.Texture:
        key = (text, width, size, color, visible)
        self.used.add(key)
        texture = self.textures.get(key)
        if texture is None:
            texture = self.renderer.texture_from_surface(
                self.text.render_block(text, width, size, color, visible),
            )
            self.textures[key] = texture
        return texture

    def _release_unused(self) -> None:
        for key in self.textures.keys() - self.used:
            self.textures.pop(key).release()
        self.used = set()

    def choice_color(self, index: int) -> RGB:
        if index == self.selected:
            return self.palette.selected
        return self.palette.choice

    def _choice_textures(
        self, width: int, size: int,
    ) -> list[moderngl.Texture]:
        if not self.revealed:
            return []
        return [
            self.texture(choice.label, width, size, self.choice_color(index))
            for index, choice in enumerate(self.page.choices)
        ]

    def draw_image(self, x: int, y: int, w: int, h: int) -> None:
        if not self.image_texture:
            return
        iw, ih = self.image_texture.width, self.image_texture.height
        dx, dy, scale = fit((iw, ih), (x, y, w, h))
        self.renderer.draw_texture(
            self.image_texture, (dx, dy, iw * scale, ih * scale),
        )

    def draw_text(self, x: int, y: int, w: int, h: int, size: int) -> None:
        self.line_height = self.text.font(size).get_linesize()
        marker = self.texture(STORY_MARKER, w, size, self.palette.selected)
        indent = self.text.font(size).size(STORY_MARKER + " ")[0]
        body = self.texture(
            self.page.text, w, size, self.palette.text, self._visible_count(),
        )
        choices = self._choice_textures(max(w - indent, 1), size)

        offsets: list[int] = []
        cursor = body.height + self.line_height
        for texture in choices:
            offsets.append(cursor)
            cursor += texture.height + self.line_height // 2
        content_height = cursor - self.line_height // 2

        self.max_scroll = max(content_height - h, 0)
        if self.reveal_selected and choices:
            top = offsets[self.selected]
            bottom = top + choices[self.selected].height
            self.scroll_offset = min(max(self.scroll_offset, bottom - h), top)
            self.reveal_selected = False
        self.scroll_offset = min(max(self.scroll_offset, 0.0), self.max_scroll)
        origin = y - round(self.scroll_offset)

        self.panel = (x, y, w, h)
        self.renderer.clip((x, y, w, h))
        self.renderer.draw_texture(
            body, (x, origin, body.width, body.height),
        )
        self.hit_rects = []
        rows = enumerate(zip(choices, offsets, strict=True))
        for index, (texture, offset) in rows:
            top = origin + offset
            self.renderer.draw_texture(
                texture, (x + indent, top, texture.width, texture.height),
            )
            if index == self.selected:
                self.renderer.draw_texture(
                    marker, (x, top, marker.width, marker.height),
                )
            self.hit_rects.append(
                (
                    x,
                    top - self.line_height / 4,
                    w,
                    texture.height + self.line_height / 2,
                ),
            )
        self.renderer.clip(None)

    @override
    def draw(self, width: int, height: int) -> None:
        palette = self.palette
        self.renderer.clear(palette.background)

        half = width // 2
        self.renderer.draw_rect(palette.panel, (half, 0, width - half, height))
        self.renderer.draw_rect(palette.divider, (half - 1, 0, 2, height))

        pad = max(16, height // 20)
        self.draw_image(pad, pad, half - 2 * pad, height - 2 * pad)

        margin = max(24, width // 32)
        scale = TEXT_SIZE_SCALES[self.game.settings.text_size]
        size = min(
            max(round(height / STORY_TEXT_LINES * scale), STORY_MIN_FONT_SIZE),
            STORY_MAX_FONT_SIZE,
        )
        text_w = max(width - half - 2 * margin, 1)
        text_h = max(height - 2 * margin, 1)
        self.draw_text(half + margin, margin, text_w, text_h, size)
        self._release_unused()

    @override
    def release(self) -> None:
        if self.image_texture:
            self.image_texture.release()
        for texture in self.textures.values():
            texture.release()
