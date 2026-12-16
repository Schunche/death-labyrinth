import math

import pygame

SLASH_SIZE = (256, 128)
SLASH_STEPS = 180
SLASH_GLOW: tuple[int, int, int] = (170, 200, 255)
SLASH_CORE: tuple[int, int, int] = (255, 250, 235)


def clamp(value: float) -> float:
    return min(max(value, 0.0), 1.0)


def ease_out(value: float) -> float:
    return 1 - (1 - clamp(value)) ** 3


def pulse(value: float) -> float:
    return math.sin(math.pi * clamp(value))


def slash_surface() -> pygame.Surface:
    width, height = SLASH_SIZE
    surface = pygame.Surface(SLASH_SIZE, pygame.SRCALPHA)
    for layer, (color, grow) in enumerate(
        ((SLASH_GLOW, 2.4), (SLASH_CORE, 1.0)),
    ):
        for step in range(SLASH_STEPS):
            t = step / (SLASH_STEPS - 1)
            x = t * width
            arc = math.sin(t * math.pi) * height * 0.12
            y = height * (0.9 - 0.75 * t) - arc
            body = math.pow(math.sin(t * math.pi), 0.7)
            radius = max(body * 7 * grow, 1)
            alpha = round(255 * body * (0.35 if layer == 0 else 1.0))
            _ = pygame.draw.circle(surface, (*color, alpha), (x, y), radius)
    return surface
