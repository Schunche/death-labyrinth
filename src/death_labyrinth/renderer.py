from array import array
from typing import final

import moderngl
import pygame

Color = tuple[float, float, float, float]

VERTEX_SHADER = """
#version 330
uniform vec2 u_viewport;
uniform vec4 u_rect;
in vec2 in_pos;
out vec2 v_uv;
void main() {
    vec2 px = u_rect.xy + in_pos * u_rect.zw;
    vec2 ndc = px / u_viewport * 2.0 - 1.0;
    gl_Position = vec4(ndc.x, -ndc.y, 0.0, 1.0);
    v_uv = vec2(in_pos.x, 1.0 - in_pos.y);
}
"""

FRAGMENT_SHADER = """
#version 330
uniform sampler2D u_texture;
uniform vec4 u_tint;
in vec2 v_uv;
out vec4 f_color;
void main() {
    f_color = texture(u_texture, v_uv) * u_tint;
}
"""


@final
class Renderer:
    def __init__(self) -> None:
        self.ctx = moderngl.create_context()
        self.ctx.enable(moderngl.BLEND)
        self.ctx.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA
        self.program = self.ctx.program(
            vertex_shader=VERTEX_SHADER, fragment_shader=FRAGMENT_SHADER
        )
        quad = array("f", [0, 0, 1, 0, 0, 1, 1, 1])
        self.vbo = self.ctx.buffer(quad.tobytes())
        self.vao = self.ctx.simple_vertex_array(self.program, self.vbo, "in_pos")
        self.white = self.ctx.texture((1, 1), 4, b"\xff\xff\xff\xff")
        self.viewport = (1, 1)

    def uniform(self, name: str) -> moderngl.Uniform:
        member = self.program[name]
        if not isinstance(member, moderngl.Uniform):
            raise TypeError(f"{name} is not a uniform")
        return member

    def set_viewport(self, width: int, height: int) -> None:
        self.viewport = (max(width, 1), max(height, 1))
        self.ctx.viewport = (0, 0, *self.viewport)
        self.uniform("u_viewport").value = self.viewport

    def clear(self, color: Color) -> None:
        self.ctx.scissor = None
        self.ctx.clear(*color)

    def clip(self, rect: tuple[int, int, int, int] | None) -> None:
        if rect is None:
            self.ctx.scissor = None
            return
        x, y, w, h = rect
        self.ctx.scissor = (x, self.viewport[1] - y - h, w, h)

    def draw_texture(
        self,
        texture: moderngl.Texture,
        x: float,
        y: float,
        w: float,
        h: float,
        tint: Color = (1.0, 1.0, 1.0, 1.0),
    ) -> None:
        texture.use(0)
        self.uniform("u_texture").value = 0
        self.uniform("u_rect").value = (x, y, w, h)
        self.uniform("u_tint").value = tint
        self.vao.render(moderngl.TRIANGLE_STRIP)

    def draw_rect(self, color: Color, x: float, y: float, w: float, h: float) -> None:
        self.draw_texture(self.white, x, y, w, h, color)

    def texture_from_surface(
        self, surface: pygame.Surface, nearest: bool = False
    ) -> moderngl.Texture:
        data = pygame.image.tobytes(surface, "RGBA", True)
        texture = self.ctx.texture(surface.get_size(), 4, data)
        texture.repeat_x = False
        texture.repeat_y = False
        if nearest:
            texture.filter = (moderngl.NEAREST, moderngl.NEAREST)
        return texture
