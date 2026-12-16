from collections.abc import Callable
from typing import final

import glfw


@final
class Window:
    def __init__(self, title: str, width: int = 1280, height: int = 720) -> None:
        if not glfw.init():
            raise RuntimeError("Failed to initialise GLFW")
        glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 3)
        glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 3)
        glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)
        glfw.window_hint(glfw.OPENGL_FORWARD_COMPAT, True)
        glfw.window_hint(glfw.RESIZABLE, True)
        handle = glfw.create_window(width, height, title, None, None)
        if not handle:
            glfw.terminate()
            raise RuntimeError("Failed to create GLFW window")

        self.handle = handle
        glfw.make_context_current(self.handle)
        glfw.swap_interval(1)

        self.size = glfw.get_framebuffer_size(self.handle)
        self.on_key: Callable[[int, int, int], None] | None = None
        self.on_char: Callable[[str], None] | None = None
        self.on_scroll: Callable[[float, float], None] | None = None
        self.on_mouse_move: Callable[[float, float], None] | None = None
        self.on_click: Callable[[float, float], None] | None = None

        _ = glfw.set_framebuffer_size_callback(self.handle, self._framebuffer_size)
        _ = glfw.set_key_callback(self.handle, self._key)
        _ = glfw.set_char_callback(self.handle, self._char)
        _ = glfw.set_scroll_callback(self.handle, self._scroll)
        _ = glfw.set_cursor_pos_callback(self.handle, self._cursor_pos)
        _ = glfw.set_mouse_button_callback(self.handle, self._mouse_button)

    def _framebuffer_size(self, _window: object, width: int, height: int) -> None:
        self.size = (width, height)

    def _key(
        self, _window: object, key: int, _scancode: int, action: int, mods: int
    ) -> None:
        if self.on_key:
            self.on_key(key, action, mods)

    def _char(self, _window: object, codepoint: int) -> None:
        if self.on_char:
            self.on_char(chr(codepoint))

    def _scroll(self, _window: object, dx: float, dy: float) -> None:
        if self.on_scroll:
            self.on_scroll(dx, dy)

    def _to_framebuffer(self, x: float, y: float) -> tuple[float, float]:
        ww, wh = glfw.get_window_size(self.handle)
        fw, fh = self.size
        return x * fw / max(ww, 1), y * fh / max(wh, 1)

    def _cursor_pos(self, _window: object, x: float, y: float) -> None:
        if self.on_mouse_move:
            self.on_mouse_move(*self._to_framebuffer(x, y))

    def _mouse_button(
        self, _window: object, button: int, action: int, _mods: int
    ) -> None:
        if self.on_click and button == glfw.MOUSE_BUTTON_LEFT and action == glfw.PRESS:
            x, y = glfw.get_cursor_pos(self.handle)
            self.on_click(*self._to_framebuffer(x, y))

    @property
    def should_close(self) -> bool:
        return bool(glfw.window_should_close(self.handle))

    def close(self) -> None:
        glfw.set_window_should_close(self.handle, True)

    def poll(self) -> None:
        glfw.poll_events()

    def swap(self) -> None:
        glfw.swap_buffers(self.handle)

    def destroy(self) -> None:
        glfw.destroy_window(self.handle)
        glfw.terminate()
