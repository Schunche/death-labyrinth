from typing import final, override

import glfw
import moderngl

from death_labyrinth.layout import fit
from death_labyrinth.page import Choice, Page, Story, load_story
from death_labyrinth.renderer import Color
from death_labyrinth.scene import Scene, SceneHost
from death_labyrinth.text import RGB

BACKGROUND: Color = (0.10, 0.07, 0.06, 1.0)
TEXT_PANEL: Color = (0.13, 0.10, 0.08, 1.0)
DIVIDER: Color = (0.36, 0.25, 0.16, 1.0)
TEXT_COLOR: RGB = (232, 218, 188)
CHOICE_COLOR: RGB = (190, 172, 140)
SELECTED_COLOR: RGB = (255, 204, 96)
MARKER = "›"
DIGIT_KEYS = (
    glfw.KEY_1,
    glfw.KEY_2,
    glfw.KEY_3,
    glfw.KEY_4,
    glfw.KEY_5,
    glfw.KEY_6,
    glfw.KEY_7,
    glfw.KEY_8,
    glfw.KEY_9,
)
KEYPAD_KEYS = (
    glfw.KEY_KP_1,
    glfw.KEY_KP_2,
    glfw.KEY_KP_3,
    glfw.KEY_KP_4,
    glfw.KEY_KP_5,
    glfw.KEY_KP_6,
    glfw.KEY_KP_7,
    glfw.KEY_KP_8,
    glfw.KEY_KP_9,
)
NUMBER_KEYS = {
    key: index for keys in (DIGIT_KEYS, KEYPAD_KEYS) for index, key in enumerate(keys)
}

TextureKey = tuple[str, int, int, RGB]
Rect = tuple[float, float, float, float]


@final
class StoryScene(Scene):
    def __init__(self, game: SceneHost, start_page: int | None = None) -> None:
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
            self.story.start if start_page is None else start_page
        )
        self.selected = 0
        self.image_texture: moderngl.Texture | None = self.image_for(self.page)

    def image_for(self, page: Page) -> moderngl.Texture | None:
        if page.image is None:
            return None
        return self.renderer.texture_from_surface(page.image, nearest=True)

    def set_page(self, number: int) -> None:
        self.page = self.story.page(number)
        if self.image_texture:
            self.image_texture.release()
        self.image_texture = self.image_for(self.page)
        self.selected = 0
        self.scroll_offset = 0.0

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
        if key == glfw.KEY_ESCAPE:
            self.game.open_menu()
        elif key in (glfw.KEY_UP, glfw.KEY_W):
            self.move(-1)
        elif key in (glfw.KEY_DOWN, glfw.KEY_S):
            self.move(1)
        elif key in (glfw.KEY_ENTER, glfw.KEY_KP_ENTER, glfw.KEY_SPACE):
            self.choose(self.page.choices[self.selected])
        elif key in NUMBER_KEYS and NUMBER_KEYS[key] < len(self.page.choices):
            self.choose(self.page.choices[NUMBER_KEYS[key]])

    @override
    def scroll(self, dy: float) -> None:
        self.scroll_offset = min(
            max(self.scroll_offset - dy * self.line_height * 2, 0.0), self.max_scroll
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
        index = self.choice_at(x, y)
        if index is not None:
            self.choose(self.page.choices[index])

    def texture(self, text: str, width: int, size: int, color: RGB) -> moderngl.Texture:
        key = (text, width, size, color)
        self.used.add(key)
        texture = self.textures.get(key)
        if texture is None:
            texture = self.renderer.texture_from_surface(
                self.text.render_block(text, width, size, color)
            )
            self.textures[key] = texture
        return texture

    def release_unused(self) -> None:
        for key in self.textures.keys() - self.used:
            self.textures.pop(key).release()
        self.used = set()

    def choice_color(self, index: int) -> RGB:
        if index == self.selected:
            return SELECTED_COLOR
        return CHOICE_COLOR

    def draw_image(self, x: int, y: int, w: int, h: int) -> None:
        if not self.image_texture:
            return
        iw, ih = self.image_texture.width, self.image_texture.height
        dx, dy, scale = fit(iw, ih, x, y, w, h)
        self.renderer.draw_texture(self.image_texture, dx, dy, iw * scale, ih * scale)

    def draw_text(self, x: int, y: int, w: int, h: int, size: int) -> None:
        self.line_height = self.text.font(size).get_linesize()
        marker = self.texture(MARKER, w, size, SELECTED_COLOR)
        indent = self.text.font(size).size(MARKER + " ")[0]
        body = self.texture(self.page.text, w, size, TEXT_COLOR)
        choices = [
            self.texture(
                choice.label, max(w - indent, 1), size, self.choice_color(index)
            )
            for index, choice in enumerate(self.page.choices)
        ]

        offsets: list[int] = []
        cursor = body.height + self.line_height
        for texture in choices:
            offsets.append(cursor)
            cursor += texture.height + self.line_height // 2
        content_height = cursor - self.line_height // 2

        self.max_scroll = max(content_height - h, 0)
        if self.reveal_selected:
            top = offsets[self.selected]
            bottom = top + choices[self.selected].height
            self.scroll_offset = min(max(self.scroll_offset, bottom - h), top)
            self.reveal_selected = False
        self.scroll_offset = min(max(self.scroll_offset, 0.0), self.max_scroll)
        origin = y - round(self.scroll_offset)

        self.panel = (x, y, w, h)
        self.renderer.clip((x, y, w, h))
        self.renderer.draw_texture(body, x, origin, body.width, body.height)
        self.hit_rects = []
        for index, (texture, offset) in enumerate(zip(choices, offsets, strict=True)):
            top = origin + offset
            self.renderer.draw_texture(
                texture, x + indent, top, texture.width, texture.height
            )
            if index == self.selected:
                self.renderer.draw_texture(marker, x, top, marker.width, marker.height)
            self.hit_rects.append(
                (
                    x,
                    top - self.line_height / 4,
                    w,
                    texture.height + self.line_height / 2,
                )
            )
        self.renderer.clip(None)

    @override
    def draw(self, width: int, height: int) -> None:
        self.renderer.clear(BACKGROUND)

        half = width // 2
        self.renderer.draw_rect(TEXT_PANEL, half, 0, width - half, height)
        self.renderer.draw_rect(DIVIDER, half - 1, 0, 2, height)

        pad = max(16, height // 20)
        self.draw_image(pad, pad, half - 2 * pad, height - 2 * pad)

        margin = max(24, width // 32)
        size = min(max(height // 32, 14), 48)
        text_w = max(width - half - 2 * margin, 1)
        text_h = max(height - 2 * margin, 1)
        self.draw_text(half + margin, margin, text_w, text_h, size)
        self.release_unused()

    @override
    def release(self) -> None:
        if self.image_texture:
            self.image_texture.release()
        for texture in self.textures.values():
            texture.release()
