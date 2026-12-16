import math
from dataclasses import dataclass
from typing import final
lazy from collections.abc import Sequence

import glfw

from death_labyrinth.vendor.glfw import (
    GAMEPAD_BUTTON_KEYS,
    GAMEPAD_JOYSTICKS,
    GAMEPAD_REPEAT_KEYS,
    GAMEPAD_SCROLL_AXIS,
    GAMEPAD_STICK_KEYS,
)

STICK_PRESS: float = 0.5
STICK_RELEASE: float = 0.35
REPEAT_DELAY: float = 0.4
REPEAT_INTERVAL: float = 0.12
SCROLL_DEADZONE: float = 0.2
SCROLL_SPEED: float = 10.0
MAX_FRAME_TIME: float = 0.1

type GamepadState = tuple[Sequence[int], Sequence[float]]


@dataclass(frozen=True)
class GamepadInput:
    keys: tuple[int, ...]
    scroll: float


def read_gamepad(joystick: int) -> GamepadState | None:
    if not glfw.joystick_is_gamepad(joystick):
        return None
    return glfw.get_gamepad_state(joystick)


def scroll_tilt(value: float) -> float:
    tilt = (abs(value) - SCROLL_DEADZONE) / (1.0 - SCROLL_DEADZONE)
    if tilt <= 0.0:
        return 0.0
    return math.copysign(min(tilt, 1.0), value)


@final
class Gamepad:
    def __init__(self) -> None:
        self.joysticks: frozenset[int] = frozenset()
        self.sticks: set[int] = set()
        self.due: dict[int, float] = {}
        self.polled: float | None = None

    def poll(self, now: float) -> GamepadInput:
        states: dict[int, GamepadState] = {}
        for joystick in GAMEPAD_JOYSTICKS:
            state = read_gamepad(joystick)
            if state is not None:
                states[joystick] = state
        joysticks = frozenset(states)
        pads = tuple(states.values())
        held = {key for key in GAMEPAD_BUTTON_KEYS if self._held(key, pads)}
        if joysticks - self.joysticks:
            self.due.update(dict.fromkeys(held, math.inf))
        self.joysticks = joysticks
        keys = tuple(
            key
            for key in GAMEPAD_BUTTON_KEYS
            if self._fire(key, held=key in held, now=now)
        )
        elapsed = 0.0 if self.polled is None else now - self.polled
        self.polled = now
        tilt = max(
            (-axes[GAMEPAD_SCROLL_AXIS] for _, axes in pads),
            key=abs,
            default=0.0,
        )
        scroll = (
            scroll_tilt(tilt)
            * SCROLL_SPEED
            * min(max(elapsed, 0.0), MAX_FRAME_TIME)
        )
        return GamepadInput(keys, scroll)

    def _held(self, key: int, pads: tuple[GamepadState, ...]) -> bool:
        mapped = GAMEPAD_BUTTON_KEYS[key]
        pressed = any(
            buttons[button] == glfw.PRESS
            for buttons, _ in pads
            for button in mapped
        )
        if key not in GAMEPAD_STICK_KEYS:
            return pressed
        axis, sign = GAMEPAD_STICK_KEYS[key]
        threshold = STICK_RELEASE if key in self.sticks else STICK_PRESS
        if any(axes[axis] * sign >= threshold for _, axes in pads):
            self.sticks.add(key)
            return True
        self.sticks.discard(key)
        return pressed

    def _fire(self, key: int, *, held: bool, now: float) -> bool:
        if not held:
            if key in self.due:
                del self.due[key]
            return False
        due = self.due.get(key)
        if due is None:
            delay = REPEAT_DELAY if key in GAMEPAD_REPEAT_KEYS else math.inf
            self.due[key] = now + delay
            return True
        if now < due:
            return False
        following = due + REPEAT_INTERVAL
        self.due[key] = following if following > now else now + REPEAT_INTERVAL
        return True
