import glfw

DIGIT_KEYS: tuple[int, ...] = (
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
KEYPAD_KEYS: tuple[int, ...] = (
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
NUMBER_KEYS: dict[int, int] = {
    key: index
    for keys in (DIGIT_KEYS, KEYPAD_KEYS)
    for index, key in enumerate(keys)
}

UP_KEYS: frozenset[int] = frozenset({glfw.KEY_UP, glfw.KEY_W})
DOWN_KEYS: frozenset[int] = frozenset({glfw.KEY_DOWN, glfw.KEY_S})
LEFT_KEYS: frozenset[int] = frozenset({glfw.KEY_LEFT, glfw.KEY_A})
RIGHT_KEYS: frozenset[int] = frozenset({glfw.KEY_RIGHT, glfw.KEY_D})
CONFIRM_KEYS: frozenset[int] = frozenset(
    {glfw.KEY_ENTER, glfw.KEY_KP_ENTER, glfw.KEY_SPACE},
)
BACK_KEYS: frozenset[int] = frozenset({glfw.KEY_ESCAPE})

PRESS: int = glfw.PRESS
PRESSED_ACTIONS: frozenset[int] = frozenset({glfw.PRESS, glfw.REPEAT})

GAMEPAD_JOYSTICKS: range = range(glfw.JOYSTICK_1, glfw.JOYSTICK_LAST + 1)
GAMEPAD_BUTTON_KEYS: dict[int, frozenset[int]] = {
    glfw.KEY_UP: frozenset({glfw.GAMEPAD_BUTTON_DPAD_UP}),
    glfw.KEY_DOWN: frozenset({glfw.GAMEPAD_BUTTON_DPAD_DOWN}),
    glfw.KEY_LEFT: frozenset({glfw.GAMEPAD_BUTTON_DPAD_LEFT}),
    glfw.KEY_RIGHT: frozenset({glfw.GAMEPAD_BUTTON_DPAD_RIGHT}),
    glfw.KEY_ENTER: frozenset(
        {glfw.GAMEPAD_BUTTON_A, glfw.GAMEPAD_BUTTON_START},
    ),
    glfw.KEY_ESCAPE: frozenset(
        {glfw.GAMEPAD_BUTTON_B, glfw.GAMEPAD_BUTTON_BACK},
    ),
}
GAMEPAD_STICK_KEYS: dict[int, tuple[int, float]] = {
    glfw.KEY_UP: (glfw.GAMEPAD_AXIS_LEFT_Y, -1.0),
    glfw.KEY_DOWN: (glfw.GAMEPAD_AXIS_LEFT_Y, 1.0),
    glfw.KEY_LEFT: (glfw.GAMEPAD_AXIS_LEFT_X, -1.0),
    glfw.KEY_RIGHT: (glfw.GAMEPAD_AXIS_LEFT_X, 1.0),
}
GAMEPAD_REPEAT_KEYS: frozenset[int] = frozenset(GAMEPAD_STICK_KEYS)
GAMEPAD_SCROLL_AXIS: int = glfw.GAMEPAD_AXIS_RIGHT_Y
