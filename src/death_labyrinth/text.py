import re
from typing import final
lazy from pathlib import Path

import pygame

from death_labyrinth.constants import (
    STORY_SPACE_PAUSE,
    STORY_STOP_PAUSE,
    STORY_STOPS,
)
from death_labyrinth.paths import FONT_PATH, PIXEL_FONT_PATH
lazy from death_labyrinth.constants import RGB

type ColorMap = tuple[tuple[str, RGB], ...]

_TAG = re.compile(r"\[([a-z]+|/)\]")


@final
class TextRenderer:
    def __init__(self) -> None:
        pygame.font.init()
        self._fonts: dict[tuple[Path, int], pygame.font.Font] = {}
        self._cache: dict[
            tuple[str, int, int, RGB, int | None, ColorMap],
            pygame.Surface,
        ] = {}

    def font(self, size: int, path: Path = FONT_PATH) -> pygame.font.Font:
        key = (path, size)
        if key not in self._fonts:
            self._fonts[key] = pygame.font.Font(path, size)
        return self._fonts[key]

    @staticmethod
    def paragraphs(text: str) -> list[str]:
        blocks: list[list[str]] = [[]]
        for line in text.splitlines():
            if line.strip():
                blocks[-1].append(line)
            elif blocks[-1]:
                blocks.append([])
        return [" ".join(" ".join(block).split()) for block in blocks if block]

    @staticmethod
    def _parse(
        text: str, colors: ColorMap,
    ) -> tuple[str, list[RGB | None]]:
        lookup = dict(colors)
        chars: list[str] = []
        styles: list[RGB | None] = []
        stack: list[RGB] = []
        position = 0
        for match in _TAG.finditer(text):
            name = str(match.group(1))
            if name == "/" and not stack:
                continue
            if name != "/" and name not in lookup:
                continue
            literal = text[position : match.start()]
            chars.append(literal)
            styles.extend([stack[-1] if stack else None] * len(literal))
            if name == "/":
                _ = stack.pop()
            else:
                stack.append(lookup[name])
            position = match.end()
        literal = text[position:]
        chars.append(literal)
        styles.extend([stack[-1] if stack else None] * len(literal))
        return "".join(chars), styles

    @staticmethod
    def strip(text: str, colors: ColorMap = ()) -> str:
        return TextRenderer._parse(text, colors)[0]

    @staticmethod
    def _styled(
        text: str, colors: ColorMap,
    ) -> list[tuple[str, list[RGB | None]]]:
        stripped, styles = TextRenderer._parse(text, colors)
        inked = iter(
            style
            for char, style in zip(stripped, styles, strict=True)
            if not char.isspace()
        )
        result: list[tuple[str, list[RGB | None]]] = []
        for paragraph in TextRenderer.paragraphs(stripped):
            spans: list[RGB | None] = []
            for char in paragraph:
                if char == " ":
                    spans.append(spans[-1])
                else:
                    spans.append(next(inked))
            result.append((paragraph, spans))
        return result

    @staticmethod
    def reveal_times(text: str, colors: ColorMap = ()) -> list[float]:
        times: list[float] = []
        elapsed = 0.0
        stripped = TextRenderer.strip(text, colors)
        for char in "".join(TextRenderer.paragraphs(stripped)):
            times.append(elapsed)
            if char in STORY_STOPS:
                elapsed += STORY_STOP_PAUSE
            elif char == " ":
                elapsed += STORY_SPACE_PAUSE
            else:
                elapsed += 1.0
        return times

    @staticmethod
    def wrap(
        paragraph: str, font: pygame.font.Font, width: int,
    ) -> list[tuple[int, str]]:
        lines: list[tuple[int, str]] = []
        start = 0
        line = ""
        index = 0
        for word in paragraph.split(" "):
            candidate = f"{line} {word}" if line else word
            if line and font.size(candidate)[0] > width:
                lines.append((start, line))
                start = index
                line = word
            else:
                line = candidate
            index += len(word) + 1
        lines.append((start, line))
        return lines

    def render_block(  # ruff: ignore[too-many-parameters, too-many-positional-parameters]
        self,
        text: str,
        width: int,
        size: int,
        color: RGB,
        visible: int | None = None,
        colors: ColorMap = (),
    ) -> pygame.Surface:
        key = (text, width, size, color, visible, colors)
        cached = self._cache.get(key)
        if cached is not None:
            return cached

        font = self.font(size)
        line_height = font.get_linesize()
        spacing = line_height // 2
        paragraphs = [
            (p, spans, self.wrap(p, font, width))
            for p, spans in self._styled(text, colors)
        ]
        lines = sum(len(wrapped) for _, _, wrapped in paragraphs)
        height = lines * line_height + spacing * max(len(paragraphs) - 1, 0)
        surface = pygame.Surface((width, max(height, 1)), pygame.SRCALPHA)
        y = 0
        offset = 0
        for paragraph, spans, wrapped in paragraphs:
            for start, line in wrapped:
                shown = line
                if visible is not None:
                    shown = line[: max(visible - offset - start, 0)]
                inks = [
                    color if style is None else style
                    for style in spans[start : start + len(shown)]
                ]
                self._draw_line(surface, font, shown, inks, y)
                y += line_height
            y += spacing
            offset += len(paragraph)

        self._cache.clear()
        self._cache[key] = surface
        return surface

    @staticmethod
    def _draw_line(
        surface: pygame.Surface,
        font: pygame.font.Font,
        line: str,
        inks: list[RGB],
        y: int,
    ) -> None:
        begin = 0
        while begin < len(line):
            end = begin + 1
            while end < len(line) and inks[end] == inks[begin]:
                end += 1
            x = font.size(line[:begin])[0] if begin else 0
            rendered = font.render(
                line[begin:end], antialias=True, color=inks[begin],
            )
            _ = surface.blit(rendered, (x, y))
            begin = end

    @staticmethod
    def _pixels(surface: pygame.Surface, pixel_scale: int) -> pygame.Surface:
        rgba = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        _ = rgba.blit(surface, (0, 0))
        return pygame.transform.scale_by(rgba, pixel_scale)

    def render_label(
        self,
        text: str,
        size: int,
        color: RGB,
        outline: RGB | None = None,
        pixel_scale: int = 1,
    ) -> pygame.Surface:
        font = self.font(size, PIXEL_FONT_PATH)
        glyphs = self._pixels(
            font.render(text, antialias=False, color=color), pixel_scale,
        )
        if outline is None:
            return glyphs.subsurface(glyphs.get_bounding_rect()).copy()
        shadow = self._pixels(
            font.render(text, antialias=False, color=outline), pixel_scale,
        )
        w, h = glyphs.get_size()
        surface = pygame.Surface((w + 2, h + 2), pygame.SRCALPHA)
        for dx in (0, 1, 2):
            for dy in (0, 1, 2):
                if dx != 1 or dy != 1:
                    _ = surface.blit(shadow, (dx, dy))
        _ = surface.blit(glyphs, (1, 1))
        return surface.subsurface(surface.get_bounding_rect()).copy()
