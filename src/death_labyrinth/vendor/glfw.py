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

PRESSED_ACTIONS: frozenset[int] = frozenset({glfw.PRESS, glfw.REPEAT})
