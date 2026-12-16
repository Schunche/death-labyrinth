from array import array
from dataclasses import dataclass
from typing import final

import moderngl
import pygame

lazy from death_labyrinth.constants import Color
lazy from death_labyrinth.layout import Rect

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

ART_FRAGMENT_SHADER = """
#version 330
uniform sampler2D u_texture;
uniform vec2 u_size;
uniform float u_time;
uniform float u_seed;
in vec2 v_uv;
out vec4 f_color;

const float CELL = 18.0;
const float TAU = 6.2831853;

float hash(vec2 p) {
    vec3 q = fract(p.xyx * 0.1031);
    q += dot(q, q.yzx + 33.33);
    return fract((q.x + q.y) * q.z);
}

float noise(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    vec2 u = f * f * (3.0 - 2.0 * f);
    float a = hash(i);
    float b = hash(i + vec2(1.0, 0.0));
    float c = hash(i + vec2(0.0, 1.0));
    float d = hash(i + vec2(1.0, 1.0));
    return mix(mix(a, b, u.x), mix(c, d, u.x), u.y);
}

float mote(vec2 p, float t) {
    float column = floor(p.x / CELL);
    float speed = mix(2.5, 6.0, hash(vec2(column, u_seed + 0.5)));
    float rise = t * speed;
    float row = floor((p.y + rise) / CELL);
    vec2 id = vec2(column, row) + u_seed * 7.0;
    if (hash(id) > 0.2) {
        return 0.0;
    }
    vec2 offset = vec2(hash(id + 3.1), hash(id + 7.7));
    offset = 3.0 + offset * (CELL - 6.0);
    float sway = 1.5 * sin(t * 0.9 + hash(id + 1.3) * TAU);
    vec2 center = vec2(column, row) * CELL + offset;
    center += vec2(sway, -rise);
    vec2 d = abs(p - floor(center) - 0.5);
    float life = sin(fract(t * 0.07 + hash(id + 5.2)) * 3.1416);
    float big = step(0.6, hash(id + 9.4));
    float core = step(d.x + d.y, 0.5);
    float arm = step(d.x + d.y, 1.5) * big * 0.4;
    return max(core, arm) * life * life;
}

void main() {
    float t = u_time;
    float breath = 0.5 + 0.5 * sin(t * 0.8 + u_seed);
    vec2 uv = (v_uv - 0.5) * (1.0 - 0.004 * breath) + 0.5;
    vec2 p = floor(vec2(uv.x, 1.0 - uv.y) * u_size) + 0.5;
    vec4 tex = texture(u_texture, vec2(p.x, u_size.y - p.y) / u_size);
    vec2 q = p / u_size.y;
    float aspect = u_size.x / u_size.y;
    vec2 drift = vec2(
        sin(t * 0.21 + u_seed) + 0.4 * sin(t * 0.53 + u_seed * 2.1),
        cos(t * 0.17 + u_seed * 1.3)
    );
    vec2 hot = vec2(0.5 * aspect, 0.4) + drift * vec2(0.07, 0.05);
    vec2 away = q - hot;
    float glow = exp(-dot(away, away) * 6.0);
    float flicker = 0.6 * noise(vec2(t * 2.3, u_seed))
        + 0.4 * noise(vec2(t * 5.7, u_seed + 9.0));
    vec2 flow = vec2(t * 0.3, -t * 0.55) + u_seed;
    float field = noise(q * 3.5 + flow) - 0.5;
    float angle = atan(away.y, away.x);
    float ray = noise(vec2(angle * 4.0 + u_seed, t * 0.12));
    ray = ray * ray * ray * exp(-length(away) * 2.5);
    float luma = dot(tex.rgb, vec3(0.299, 0.587, 0.114));
    float warm = clamp((tex.r - tex.b) * 2.5, 0.0, 1.0);
    float light = glow * (0.45 + 0.55 * flicker) * 0.18
        + field * 0.07 * (0.6 + 0.4 * flicker)
        + ray * 0.12 * luma;
    float highlight = smoothstep(0.6, 0.95, luma);
    light *= mix(0.35, 1.0, warm) * (1.0 - 0.6 * highlight);
    vec3 tint = vec3(1.0, 0.94, 0.82);
    vec3 color = tex.rgb * (1.0 + light * tint);
    vec3 ember = vec3(1.0, 0.68, 0.34);
    color += ember * mote(p, t) * (0.24 + 0.22 * glow);
    f_color = vec4(clamp(color, 0.0, 1.0), tex.a);
}
"""

POST_VERTEX_SHADER = """
#version 330
in vec2 in_pos;
out vec2 v_uv;
void main() {
    gl_Position = vec4(in_pos * 2.0 - 1.0, 0.0, 1.0);
    v_uv = in_pos;
}
"""

POST_FRAGMENT_SHADER = """
#version 330
uniform sampler2D u_scene;
uniform vec2 u_resolution;
uniform float u_time;
uniform float u_strength;
uniform float u_danger;
uniform vec4 u_flash;
in vec2 v_uv;
out vec4 f_color;

float hash(vec2 p) {
    return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453);
}

void main() {
    vec3 color = texture(u_scene, v_uv).rgb;
    float edge = length(v_uv - 0.5);
    float vignette = mix(1.0, 0.62, smoothstep(0.3, 0.75, edge));
    float flicker = 1.0
        + 0.025 * sin(u_time * 7.3) * sin(u_time * 3.1 + 1.7)
        + 0.012 * sin(u_time * 17.0);
    vec2 cell = floor(v_uv * u_resolution);
    float grain = (hash(cell + floor(u_time * 24.0)) - 0.5) * 0.035;
    vec3 lit = color * vignette * flicker + grain;
    float phase = fract(u_time * 1.1);
    float beat = exp(-pow((phase - 0.08) * 12.0, 2.0))
        + 0.65 * exp(-pow((phase - 0.3) * 12.0, 2.0));
    float rim = smoothstep(0.25, 0.8, edge);
    float danger = u_danger * rim * (0.5 + 0.5 * beat);
    vec3 blood = vec3(0.36, 0.015, 0.02) * (0.6 + 0.4 * beat);
    lit = mix(lit, blood + lit * vec3(0.55, 0.18, 0.16), danger);
    vec3 shown = mix(color, lit, u_strength);
    f_color = vec4(mix(shown, u_flash.rgb, u_flash.a), 1.0);
}
"""


@dataclass(frozen=True)
class Mood:
    danger: float = 0.0
    flash: Color = (0.0, 0.0, 0.0, 0.0)


CALM = Mood()


@final
class Renderer:
    def __init__(self) -> None:
        self.ctx = moderngl.create_context()
        self.ctx.enable(moderngl.BLEND)
        self.ctx.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA
        self.program = self.ctx.program(
            vertex_shader=VERTEX_SHADER, fragment_shader=FRAGMENT_SHADER,
        )
        quad = array("f", [0, 0, 1, 0, 0, 1, 1, 1])
        self.vbo = self.ctx.buffer(quad.tobytes())
        self.vao = self.ctx.simple_vertex_array(
            self.program, self.vbo, "in_pos",
        )
        self.white = self.ctx.texture((1, 1), 4, b"\xff\xff\xff\xff")
        self.viewport = (1, 1)
        self.time = 0.0
        self.art_program = self.ctx.program(
            vertex_shader=VERTEX_SHADER, fragment_shader=ART_FRAGMENT_SHADER,
        )
        self.art_vao = self.ctx.simple_vertex_array(
            self.art_program, self.vbo, "in_pos",
        )
        self.post = self.ctx.program(
            vertex_shader=POST_VERTEX_SHADER,
            fragment_shader=POST_FRAGMENT_SHADER,
        )
        self.post_vao = self.ctx.simple_vertex_array(
            self.post, self.vbo, "in_pos",
        )
        self.scene_texture: moderngl.Texture | None = None
        self.scene_fbo: moderngl.Framebuffer | None = None
        self.scene_size: tuple[int, int] = (0, 0)

    @staticmethod
    def _uniform(program: moderngl.Program, name: str) -> moderngl.Uniform:
        member = program[name]
        if not isinstance(member, moderngl.Uniform):
            msg = f"{name} is not a uniform"
            raise TypeError(msg)
        return member

    def uniform(self, name: str) -> moderngl.Uniform:
        return self._uniform(self.program, name)

    def _scene_target(
        self, width: int, height: int,
    ) -> tuple[moderngl.Texture, moderngl.Framebuffer]:
        texture, fbo = self.scene_texture, self.scene_fbo
        if texture is not None and fbo is not None:
            if self.scene_size == (width, height):
                return texture, fbo
            fbo.release()
            texture.release()
        texture = self.ctx.texture((width, height), 4)
        texture.filter = (moderngl.NEAREST, moderngl.NEAREST)
        attachments: list[moderngl.Texture] = [texture]
        fbo = self.ctx.framebuffer(color_attachments=attachments)
        self.scene_texture, self.scene_fbo = texture, fbo
        self.scene_size = (width, height)
        return texture, fbo

    def begin_frame(self, width: int, height: int, time: float) -> None:
        self.time = time
        _, fbo = self._scene_target(max(width, 1), max(height, 1))
        fbo.use()
        self.set_viewport(width, height)

    def end_frame(
        self, time: float, *, effects: bool, mood: Mood = CALM,
    ) -> None:
        texture = self.scene_texture
        if texture is None:
            return
        self.ctx.scissor = None
        self.ctx.screen.use()
        width, height = self.viewport
        self.ctx.viewport = (0, 0, width, height)
        self.ctx.disable(moderngl.BLEND)
        texture.use(0)
        self._uniform(self.post, "u_scene").value = 0
        self._uniform(self.post, "u_resolution").value = self.viewport
        self._uniform(self.post, "u_time").value = time
        self._uniform(self.post, "u_strength").value = 1.0 if effects else 0.0
        self._uniform(self.post, "u_danger").value = min(
            max(mood.danger, 0.0), 1.0,
        )
        self._uniform(self.post, "u_flash").value = mood.flash
        self.post_vao.render(moderngl.TRIANGLE_STRIP)
        self.ctx.enable(moderngl.BLEND)

    def set_viewport(self, width: int, height: int) -> None:
        self.viewport = (max(width, 1), max(height, 1))
        self.ctx.viewport = (0, 0, *self.viewport)
        self.uniform("u_viewport").value = self.viewport
        self._uniform(self.art_program, "u_viewport").value = self.viewport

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
        rect: Rect,
        tint: Color = (1.0, 1.0, 1.0, 1.0),
    ) -> None:
        texture.use(0)
        self.uniform("u_texture").value = 0
        self.uniform("u_rect").value = rect
        self.uniform("u_tint").value = tint
        self.vao.render(moderngl.TRIANGLE_STRIP)

    def draw_art(
        self,
        texture: moderngl.Texture,
        rect: Rect,
        *,
        living: bool = True,
        seed: float = 0.0,
    ) -> None:
        if not living:
            self.draw_texture(texture, rect)
            return
        program = self.art_program
        texture.use(0)
        self._uniform(program, "u_texture").value = 0
        self._uniform(program, "u_rect").value = rect
        self._uniform(program, "u_size").value = (
            texture.width,
            texture.height,
        )
        self._uniform(program, "u_time").value = self.time
        self._uniform(program, "u_seed").value = seed
        self.art_vao.render(moderngl.TRIANGLE_STRIP)

    def draw_rect(self, color: Color, rect: Rect) -> None:
        self.draw_texture(self.white, rect, color)

    def texture_from_surface(
        self, surface: pygame.Surface, *, nearest: bool = False,
    ) -> moderngl.Texture:
        data = pygame.image.tobytes(surface, "RGBA", flipped=True)
        texture = self.ctx.texture(surface.get_size(), 4, data)
        texture.repeat_x = False
        texture.repeat_y = False
        if nearest:
            texture.filter = (moderngl.NEAREST, moderngl.NEAREST)
        return texture
