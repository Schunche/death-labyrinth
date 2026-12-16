from typing import final
lazy from pathlib import Path

import pygame

from death_labyrinth.paths import FONT_PATH, PIXEL_FONT_PATH
lazy from death_labyrinth.constants import RGB


@final
class TextRenderer:
    def __init__(self) -> None:
        pygame.font.init()
        self._fonts: dict[tuple[Path, int], pygame.font.Font] = {}
        self._cache: dict[tuple[str, int, int, RGB], pygame.Surface] = {}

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

    def render_block(
        self, text: str, width: int, size: int, color: RGB,
    ) -> pygame.Surface:
        key = (text, width, size, color)
        cached = self._cache.get(key)
        if cached is not None:
            return cached

        font = self.font(size)
        spacing = font.get_linesize() // 2
        rendered = [
            font.render(p, antialias=True, color=color, wraplength=width)
            for p in self.paragraphs(text)
        ]
        height = sum(s.get_height() for s in rendered) + spacing * max(
            len(rendered) - 1, 0,
        )
        surface = pygame.Surface((width, max(height, 1)), pygame.SRCALPHA)
        y = 0
        for part in rendered:
            _ = surface.blit(part, (0, y))
            y += part.get_height() + spacing

        self._cache.clear()
        self._cache[key] = surface
        return surface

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
