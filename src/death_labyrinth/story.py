import math
import time
from bisect import bisect_right
from collections import Counter
from dataclasses import dataclass, field
from typing import final, override
lazy from pathlib import Path

import pygame
lazy import moderngl

from death_labyrinth.audio import Sound, Track
from death_labyrinth.character import start_fight
from death_labyrinth.constants import (
    ATTACK_LABEL,
    DEATH_CHOICE,
    DIE_SIDES,
    FIGHT_BAR,
    FIGHT_DICE,
    FIGHT_DRAIN_TIME,
    FIGHT_FLOAT_TIME,
    FIGHT_HIT,
    FIGHT_HIT_TIME,
    FIGHT_LEGEND,
    FIGHT_LOST,
    FIGHT_LUNGE,
    FIGHT_OUTCOME_DELAY,
    FIGHT_POWER,
    FIGHT_ROLLING,
    FIGHT_ROUND,
    FIGHT_SHAKE,
    FIGHT_SKILL,
    FIGHT_TIE,
    FIGHT_TITLE,
    FIGHT_UNKNOWN,
    FIGHT_WON,
    FIGHT_WOUNDED,
    ITEM_UNIT,
    ITEMS_EMPTY,
    ITEMS_LABEL,
    LOOT_DELAY,
    LOOT_FLY_TIME,
    LOOT_GLOW_TIME,
    LOOT_HOLD_TIME,
    LOOT_POP_TIME,
    LOOT_TEXT,
    LUCK_LABEL,
    PAGE_FADE_TIME,
    PLAYER_LABEL,
    RGB,
    ROLL_FLICKER_TIME,
    ROLL_PENDING,
    ROLL_SHOW_TIME,
    ROLL_SPIN_TIME,
    SKILL_LABEL,
    SLASH_RISE_TIME,
    SLASH_SWING_TIME,
    SLASH_TOTAL_TIME,
    STAMINA_LABEL,
    STATS_SEPARATOR,
    STORY_MARKER,
    STORY_MAX_FONT_SIZE,
    STORY_MIN_FONT_SIZE,
    STORY_TEXT_LINES,
    TYPE_SOUND_GAP,
    Color,
)
from death_labyrinth.fx import clamp, ease_out, pulse, slash_surface
from death_labyrinth.layout import fit
from death_labyrinth.page import Choice, ChoiceAction
from death_labyrinth.paths import HANDS_IMAGE, SWORD_HANDS_IMAGE
from death_labyrinth.renderer import CALM, Mood
from death_labyrinth.scene import Scene, SceneHost
from death_labyrinth.settings import TEXT_SIZE_SCALES, TEXT_SPEEDS
from death_labyrinth.steam import Achievement
from death_labyrinth.text import TextRenderer
from death_labyrinth.themes import story_palette
from death_labyrinth.vendor.glfw import (
    BACK_KEYS,
    CONFIRM_KEYS,
    DOWN_KEYS,
    NUMBER_KEYS,
    UP_KEYS,
)
lazy from death_labyrinth.character import Fight, Roll, Round
lazy from death_labyrinth.layout import Rect
lazy from death_labyrinth.page import Page, Story
lazy from death_labyrinth.text import ColorMap
lazy from death_labyrinth.themes import StoryPalette

type TextureKey = tuple[str, int, int, RGB, int | None, ColorMap]
ROLL_STEP_TIME = ROLL_SPIN_TIME + ROLL_SHOW_TIME
FLICKER_MIX = 2654435761
HURT_TINT = (0.75, 0.05, 0.02)
STRIKE_TINT = (1.0, 0.95, 0.85)
SPORE_TINT = (0.32, 0.22, 0.10)
DEAD_TINT: Color = (0.35, 0.0, 0.0, 0.5)
DEFEAT_TINT = 0.35
ENEMY_LUNGE = 0.08
FLOAT_RISE = 0.18
SPLIT = 0.05


@final
@dataclass(frozen=True)
class Attack:
    label: str = ATTACK_LABEL


type Option = Choice | Attack


@dataclass
class Motion:
    shake: float = 0.0
    zoom: float = 1.0
    lunge: float = 0.0
    rise: float = 0.0
    split: float = 0.0
    slash: float = 0.0
    slash_alpha: float = 0.0
    sword: bool = False
    tints: list[Color] = field(default_factory=list[Color])


@dataclass(frozen=True)
class Piece:
    texture: moderngl.Texture | None
    rect: Rect
    color: Color = (1.0, 1.0, 1.0, 1.0)


def rgba(color: RGB, alpha: float = 1.0) -> Color:
    return (color[0] / 255, color[1] / 255, color[2] / 255, alpha)


def flicker_face(bucket: int, salt: int) -> int:
    return ((bucket + 1) * FLICKER_MIX >> salt % 16) % DIE_SIDES + 1


def dice_text(dice: tuple[int, ...], bonus: int) -> str:
    return " + ".join(str(value) for value in (*dice, bonus))


def flicker_dice(roll: Roll, elapsed: float, salt: int) -> tuple[int, ...]:
    bucket = int(elapsed / ROLL_FLICKER_TIME)
    return tuple(
        flicker_face(bucket, salt + die) for die in range(len(roll.dice))
    )


def outcome_text(fight: Fight, attack: Round) -> str:
    player, enemy = attack.player.total, attack.enemy.total
    name = fight.enemy.name
    if attack.enemy_damage:
        return FIGHT_HIT.format(
            player=player, enemy=enemy, name=name, damage=attack.enemy_damage,
        )
    if attack.player_damage:
        return FIGHT_WOUNDED.format(
            player=player, enemy=enemy, name=name, damage=attack.player_damage,
        )
    return FIGHT_TIE.format(player=player, enemy=enemy)


def stat_text(
    index: int, label: str, roll: Roll, value: str, elapsed: float,
) -> str:
    phase = elapsed - index * ROLL_STEP_TIME
    if phase < 0:
        return f"{label} {ROLL_PENDING}"
    if phase < ROLL_SPIN_TIME:
        faces = flicker_dice(roll, elapsed, index * 5)
        return f"{label} {dice_text(faces, roll.bonus)}"
    if phase < ROLL_STEP_TIME:
        return f"{label} {dice_text(roll.dice, roll.bonus)}"
    return f"{label} {value}"


def items_text(items: tuple[str, ...]) -> str:
    counts = Counter(items)
    names = [
        name if count == 1 else f"{name} ({count} {ITEM_UNIT})"
        for name, count in counts.items()
    ]
    return ", ".join(names) or ITEMS_EMPTY


@final
class StoryScene(Scene):
    def __init__(
        self,
        game: SceneHost,
        story: Story,
        start_page: int | None = None,
        *,
        animate: bool = True,
    ) -> None:
        super().__init__(game)
        self.rolled_at = time.monotonic() if animate else float("-inf")
        self.hands = self._overlay(HANDS_IMAGE)
        self.sword_hands = self._overlay(SWORD_HANDS_IMAGE)
        self.slash = self.renderer.texture_from_surface(slash_surface())
        self.textures: dict[TextureKey, moderngl.Texture] = {}
        self.used: set[TextureKey] = set()
        self.hit_rects: list[Rect] = []
        self.panel: Rect = (0, 0, 0, 0)
        self.image_rect: Rect = (0, 0, 1, 1)
        self.items_anchor: tuple[float, float] = (0.0, 0.0)
        self.scroll_offset = 0.0
        self.max_scroll = 0.0
        self.line_height = 24
        self.font_size = 20
        self.reveal_selected = False
        self.story: Story = story
        number = story.start if start_page is None else start_page
        self.page: Page = story.page(number)
        self.selected = 0
        self.page_started = time.monotonic()
        self.reveal_times: list[float] = []
        self.revealed = True
        self.shown = 0
        self.typed_at = 0.0
        self.fight: Fight | None = None
        self.round_at: float | None = None
        self.fired: set[str] = set()
        self.loot: tuple[str, ...] = ()
        self.loot_at: float | None = None
        self.action: Choice | None = None
        self.action_at = 0.0
        self.image_texture: moderngl.Texture = self._image_for(self.page)
        self._set_page(number)

    @property
    def palette(self) -> StoryPalette:
        return story_palette(self.game.settings)

    @property
    def living(self) -> bool:
        return not self.game.settings.high_contrast

    @property
    def colors(self) -> ColorMap:
        p = self.palette
        return (
            ("skill", p.skill),
            ("stamina", p.stamina),
            ("luck", p.luck),
            ("gold", p.gold),
            ("good", p.good),
            ("bad", p.bad),
            ("muted", p.muted),
            ("enemy", p.enemy),
        )

    @property
    def speed(self) -> float:
        return TEXT_SPEEDS[self.game.settings.text_speed]

    def _visible_count(self) -> int | None:
        if self.revealed:
            return None
        units = (time.monotonic() - self.page_started) * self.speed
        count = bisect_right(self.reveal_times, units)
        if count < len(self.reveal_times):
            return count
        self.revealed = True
        return None

    def _overlay(self, path: Path) -> moderngl.Texture:
        image = pygame.image.load(path)
        return self.renderer.texture_from_surface(image, nearest=True)

    def _sound(self, sound: Sound) -> None:
        self.game.audio.play(sound)

    def _once(self, key: str, sound: Sound) -> None:
        if key not in self.fired:
            self.fired.add(key)
            self._sound(sound)

    def _round_time(self) -> float | None:
        if self.round_at is None:
            return None
        return time.monotonic() - self.round_at

    @property
    def rolling(self) -> bool:
        elapsed = self._round_time()
        return elapsed is not None and elapsed < ROLL_SPIN_TIME

    @property
    def busy(self) -> bool:
        return self.rolling or self.action is not None

    def _impact(self) -> tuple[float, Round] | None:
        elapsed = self._round_time()
        if self.fight is None or elapsed is None:
            return None
        progress = (elapsed - ROLL_SPIN_TIME) / FIGHT_HIT_TIME
        return progress, self.fight.rounds[-1]

    def _options(self) -> tuple[Option, ...]:
        if not self.revealed or self.busy:
            return ()
        fight = self.fight
        if fight is None or fight.won:
            return self.page.choices
        if self.game.character.dead:
            return (Choice(DEATH_CHOICE, None),)
        return (Attack(),)

    def _attack(self) -> None:
        if self.fight is None or self.busy:
            return
        self.fight = self.game.strike(self.fight)
        self.round_at = time.monotonic()
        self.fired = set()
        self.selected = 0
        self.reveal_selected = True
        self._sound(Sound.DICE)

    def _image_for(self, page: Page) -> moderngl.Texture:
        return self.renderer.texture_from_surface(page.image, nearest=True)

    def _set_page(self, number: int) -> None:
        self.page = self.story.page(number)
        self.image_texture.release()
        self.image_texture = self._image_for(self.page)
        self.selected = 0
        self.scroll_offset = 0.0
        self.page_started = time.monotonic()
        self.reveal_times = TextRenderer.reveal_times(self.page.text)
        self.revealed = self.speed <= 0
        self.shown = 0
        enemy = self.page.enemy
        first = number not in self.game.character.visited
        self.fight = None if enemy is None or not first else start_fight(enemy)
        self.round_at = None
        self.fired = set()
        self.loot = self.page.items if first else ()
        self.loot_at = None
        self.action = None
        self.game.visit(number, self.page.items)

    def _choose(self, choice: Option) -> None:
        if isinstance(choice, Attack):
            self._attack()
            return
        if choice.action is ChoiceAction.SLASH:
            self._sound(Sound.SELECT)
            self.action = choice
            self.action_at = time.monotonic()
            self.game.achieve(Achievement.SLASH)
            self.fired = set()
        elif choice.target is None:
            self._sound(Sound.SELECT)
            self.game.open_menu()
        else:
            self._sound(Sound.PAGE)
            self._set_page(choice.target)

    def _move(self, step: int) -> None:
        options = self._options()
        if options:
            self.selected = (self.selected + step) % len(options)
            self.reveal_selected = True
            self._sound(Sound.MOVE)

    def _pick(self, index: int) -> None:
        options = self._options()
        if index < len(options):
            self._choose(options[index])

    @override
    def key(self, key: int, mods: int) -> None:
        if key in BACK_KEYS:
            self._sound(Sound.BACK)
            self.game.open_menu()
        elif not self.revealed:
            if key in CONFIRM_KEYS or key in NUMBER_KEYS:
                self.revealed = True
        elif key in UP_KEYS:
            self._move(-1)
        elif key in DOWN_KEYS:
            self._move(1)
        elif key in CONFIRM_KEYS:
            self._pick(self.selected)
        elif key in NUMBER_KEYS:
            self._pick(NUMBER_KEYS[key])

    @override
    def scroll(self, dy: float) -> None:
        step = dy * self.line_height * 2
        self.scroll_offset = min(
            max(self.scroll_offset - step, 0.0), self.max_scroll,
        )

    def _choice_at(self, x: float, y: float) -> int | None:
        px, py, pw, ph = self.panel
        if not (px <= x < px + pw and py <= y < py + ph):
            return None
        for index, (rx, ry, rw, rh) in enumerate(self.hit_rects):
            if rx <= x < rx + rw and ry <= y < ry + rh:
                return index
        return None

    @override
    def mouse_move(self, x: float, y: float) -> None:
        index = self._choice_at(x, y)
        if index is not None and index != self.selected:
            self.selected = index
            self._sound(Sound.MOVE)

    @override
    def click(self, x: float, y: float) -> None:
        if not self.revealed:
            self.revealed = True
            return
        index = self._choice_at(x, y)
        if index is not None:
            self._pick(index)

    @override
    def mood(self) -> Mood:
        danger = self._danger()
        flash = self._flash()
        if not danger and flash is None:
            return CALM
        return Mood(danger=danger, flash=flash or (0.0, 0.0, 0.0, 0.0))

    @override
    def track(self) -> Track | None:
        fight = self.fight
        if fight is None or fight.won:
            return Track.STORY
        if self.game.character.dead:
            return None
        return Track.FIGHT

    def _danger(self) -> float:
        fight = self.fight
        if fight is None or (fight.won and not self.rolling):
            return 0.0
        character = self.game.character
        if character.dead:
            return 1.0
        lost = 1 - character.current.stamina / character.initial.stamina
        return 0.25 + 0.75 * lost

    def _flash(self) -> Color | None:
        impact = self._impact()
        if impact is not None and 0 <= impact[0] < 1:
            progress, attack = impact
            fade = 1 - progress
            if attack.player_damage:
                return (0.8, 0.0, 0.0, 0.35 * fade)
            if attack.enemy_damage:
                return (1.0, 0.95, 0.8, 0.15 * fade)
            return (1.0, 1.0, 1.0, 0.12 * fade)
        if self.action is not None:
            elapsed = time.monotonic() - self.action_at
            swing = SLASH_RISE_TIME + SLASH_SWING_TIME * 0.6
            strength = 1 - abs(elapsed - swing) / 0.15
            if strength > 0:
                return (1.0, 1.0, 1.0, 0.2 * strength)
        return None

    def _texture(
        self,
        text: str,
        width: int,
        size: int,
        color: RGB,
        visible: int | None = None,
    ) -> moderngl.Texture:
        colors = self.colors
        key = (text, width, size, color, visible, colors)
        self.used.add(key)
        texture = self.textures.get(key)
        if texture is None:
            texture = self.renderer.texture_from_surface(
                self.text.render_block(
                    text, width, size, color, visible, colors,
                ),
            )
            self.textures[key] = texture
        return texture

    def _release_unused(self) -> None:
        for key in self.textures.keys() - self.used:
            self.textures.pop(key).release()
        self.used = set()

    def _choice_color(self, index: int) -> RGB:
        if index == self.selected:
            return self.palette.selected
        return self.palette.choice

    def _choice_textures(
        self, width: int, size: int,
    ) -> list[moderngl.Texture]:
        return [
            self._texture(choice.label, width, size, self._choice_color(index))
            for index, choice in enumerate(self._options())
        ]

    def _fight_motion(self, motion: Motion) -> None:
        fight = self.fight
        elapsed = self._round_time()
        if fight is None:
            return
        motion.sword = True
        if elapsed is None:
            return
        attack = fight.rounds[-1]
        progress = (elapsed - ROLL_SPIN_TIME) / FIGHT_HIT_TIME
        if 0 <= progress < 1:
            fade = 1 - progress
            if attack.player_damage:
                motion.shake = math.sin(progress * 40) * fade * FIGHT_SHAKE
                motion.zoom = 1 + ENEMY_LUNGE * pulse(progress * 2)
                motion.tints.append((*HURT_TINT, 0.45 * fade))
            elif attack.enemy_damage:
                motion.lunge = pulse(progress) * FIGHT_LUNGE
                motion.zoom = 1 - 0.03 * pulse(progress)
                motion.slash = ease_out(progress * 3)
                motion.slash_alpha = fade
                motion.tints.append((*STRIKE_TINT, 0.25 * fade))
            else:
                motion.shake = math.sin(progress * 60) * fade * 0.01
                motion.lunge = pulse(progress) * FIGHT_LUNGE * 0.4
        settle = clamp((elapsed - ROLL_SPIN_TIME) / 0.8)
        if self.game.character.dead:
            red, green, blue, alpha = DEAD_TINT
            motion.tints.append((red, green, blue, alpha * settle))
        elif fight.won:
            motion.tints.append((0.0, 0.0, 0.0, DEFEAT_TINT * settle))

    def _slash_motion(self, motion: Motion) -> None:
        choice = self.action
        if choice is None:
            return
        elapsed = time.monotonic() - self.action_at
        motion.sword = True
        motion.rise = 1 - ease_out(elapsed / SLASH_RISE_TIME)
        swing = (elapsed - SLASH_RISE_TIME) / SLASH_SWING_TIME
        if swing >= 0:
            self._once("slash", Sound.SLASH)
            motion.lunge = pulse(swing) * FIGHT_LUNGE * 1.3
            motion.slash = ease_out(swing)
            motion.slash_alpha = 1 - clamp((swing - 1) / 1.3)
        cut = elapsed - SLASH_RISE_TIME - SLASH_SWING_TIME * 0.8
        motion.split = ease_out(cut / 0.6) * SPLIT if cut > 0 else 0.0
        spores = clamp((cut - 0.15) / 0.6)
        motion.tints.append((*SPORE_TINT, 0.75 * spores))
        if elapsed >= SLASH_TOTAL_TIME and choice.target is not None:
            self._sound(Sound.PAGE)
            self._set_page(choice.target)

    def _motion(self) -> Motion:
        motion = Motion()
        self._fight_motion(motion)
        self._slash_motion(motion)
        if self.page.enemy is not None:
            motion.sword = True
        return motion

    def _draw_picture(self, motion: Motion, rect: Rect) -> None:
        dx, dy, aw, ah = rect
        texture = self.image_texture
        zw, zh = aw * motion.zoom, ah * motion.zoom
        left = dx + aw / 2 - zw / 2 + motion.shake * aw
        top = dy + ah / 2 - zh / 2
        seed = float(self.page.number)
        if motion.split <= 0:
            self.renderer.draw_art(
                texture, (left, top, zw, zh), living=self.living, seed=seed,
            )
            return
        offset = motion.split * aw
        half = round(ah / 2)
        x, y, w = round(dx), round(dy), round(aw)
        self.renderer.clip((x, y, w, half))
        self.renderer.draw_art(
            texture,
            (left + offset, top - offset / 2, zw, zh),
            living=self.living,
            seed=seed,
        )
        self.renderer.clip((x, y + half, w, round(ah) - half))
        self.renderer.draw_art(
            texture,
            (left - offset, top + offset / 2, zw, zh),
            living=self.living,
            seed=seed,
        )

    def _draw_image(self, x: int, y: int, w: int, h: int) -> None:
        texture = self.image_texture
        dx, dy, scale = fit((texture.width, texture.height), (x, y, w, h))
        aw, ah = texture.width * scale, texture.height * scale
        self.image_rect = (dx, dy, aw, ah)
        motion = self._motion()
        frame = (round(dx), round(dy), round(aw), round(ah))
        self.renderer.clip(frame)
        self._draw_picture(motion, self.image_rect)
        self.renderer.clip(frame)
        hands = self.sword_hands if motion.sword else self.hands
        hw = aw * (1 + motion.lunge)
        hh = hw * hands.height / hands.width
        top = dy + ah - hh + motion.rise * hh
        self.renderer.draw_texture(
            hands, (dx + aw / 2 - hw / 2 + motion.shake * aw, top, hw, hh),
        )
        if motion.slash > 0 and motion.slash_alpha > 0:
            self.renderer.clip(
                (frame[0], frame[1], round(aw * motion.slash), frame[3]),
            )
            sh = aw * self.slash.height / self.slash.width
            self.renderer.draw_texture(
                self.slash,
                (dx, dy + ah * 0.42 - sh / 2, aw, sh),
                (1.0, 1.0, 1.0, motion.slash_alpha),
            )
        self.renderer.clip(None)
        for tint in motion.tints:
            self.renderer.draw_rect(tint, self.image_rect)
        self._draw_damage()

    def _draw_damage(self) -> None:
        impact = self._impact()
        if impact is None:
            return
        progress, attack = impact
        age = progress * FIGHT_HIT_TIME / FIGHT_FLOAT_TIME
        if not 0 <= age < 1:
            return
        if attack.player_damage:
            text, color, anchor = (
                f"-{attack.player_damage}", self.palette.bad, 0.78,
            )
        elif attack.enemy_damage:
            text, color, anchor = (
                f"-{attack.enemy_damage}", self.palette.gold, 0.35,
            )
        else:
            return
        dx, dy, aw, ah = self.image_rect
        label = self._texture(text, round(aw), self.font_size * 3, color)
        width = self.text.font(self.font_size * 3).size(text)[0]
        rise = ease_out(age) * FLOAT_RISE * ah
        alpha = 1 - clamp((age - 0.6) / 0.4)
        self.renderer.draw_texture(
            label,
            (
                dx + aw / 2 - width / 2,
                dy + ah * anchor - rise - label.height / 2,
                label.width,
                label.height,
            ),
            (1.0, 1.0, 1.0, alpha),
        )

    def _loot_time(self) -> float | None:
        if not self.loot or not self.revealed:
            return None
        if self.loot_at is None:
            self.loot_at = time.monotonic() + LOOT_DELAY
        return time.monotonic() - self.loot_at

    def _loot_landed(self) -> bool:
        elapsed = self._loot_time()
        landing = LOOT_POP_TIME + LOOT_HOLD_TIME + LOOT_FLY_TIME
        return elapsed is None or elapsed >= landing

    def _draw_loot(self) -> None:  # ruff: ignore[too-many-locals]
        elapsed = self._loot_time()
        if elapsed is None or elapsed < 0:
            return
        self._once("coin", Sound.COIN)
        landing = LOOT_POP_TIME + LOOT_HOLD_TIME + LOOT_FLY_TIME
        if elapsed >= landing:
            return
        counts = Counter(self.loot)
        size = self.font_size * 2
        dx, dy, aw, ah = self.image_rect
        tx, ty = self.items_anchor
        pop = ease_out(elapsed / LOOT_POP_TIME)
        flight = elapsed - LOOT_POP_TIME - LOOT_HOLD_TIME
        fly = ease_out(flight / LOOT_FLY_TIME)
        for row, (name, count) in enumerate(counts.items()):
            text = LOOT_TEXT.format(count=count, name=name)
            label = self._texture(text, round(aw), size, self.palette.gold)
            width = self.text.font(size).size(text)[0]
            sx = dx + aw / 2 - width / 2
            sy = dy + ah * 0.3 + row * label.height
            scale = (0.6 + 0.4 * pop) * (1 - 0.5 * fly)
            x = sx + (tx - sx) * fly
            y = sy + (ty - sy) * fly
            self.renderer.draw_texture(
                label,
                (x, y, label.width * scale, label.height * scale),
                (1.0, 1.0, 1.0, pop * (1 - 0.6 * fly)),
            )

    def _shown_staminas(self) -> tuple[float, float | None]:
        character = self.game.character
        fight = self.fight
        if fight is None:
            return character.current.stamina, None
        elapsed = self._round_time()
        if elapsed is None or not fight.rounds:
            return character.current.stamina, fight.stamina
        attack = fight.rounds[-1]
        drain = clamp((elapsed - ROLL_SPIN_TIME) / FIGHT_DRAIN_TIME)
        player = attack.player_stamina - attack.player_damage * drain
        enemy = attack.enemy_stamina - attack.enemy_damage * drain
        return max(player, 0.0), max(enemy, 0.0)

    def _status_text(self, *, animated: bool) -> str:
        character = self.game.character
        stats = character.current
        player_stamina, _ = self._shown_staminas()
        stamina_value = f"{round(player_stamina)}/{character.initial.stamina}"
        elapsed = (
            time.monotonic() - self.rolled_at if animated else float("inf")
        )
        skill, stamina, luck = character.rolls
        player = STATS_SEPARATOR.join(
            (
                stat_text(
                    0, f"[skill]{SKILL_LABEL}[/]", skill, str(stats.skill),
                    elapsed,
                ),
                stat_text(
                    1, f"[stamina]{STAMINA_LABEL}[/]", stamina,
                    stamina_value, elapsed,
                ),
                stat_text(
                    2, f"[luck]{LUCK_LABEL}[/]", luck, str(stats.luck),
                    elapsed,
                ),
            ),
        )
        items = character.items
        if animated and not self._loot_landed():
            items = items[: len(items) - len(self.loot)]
        listed = items_text(items)
        glow = self._loot_time()
        landing = LOOT_POP_TIME + LOOT_HOLD_TIME + LOOT_FLY_TIME
        if glow is not None and 0 <= glow - landing < LOOT_GLOW_TIME:
            listed = f"[gold]{listed}[/]"
        return "\n\n".join(
            (f"{PLAYER_LABEL}: {player}", f"{ITEMS_LABEL}: {listed}"),
        )

    def _draw_status(self, x: int, bottom: int, w: int, size: int) -> int:
        color = self.palette.text
        final = self._status_text(animated=False)
        current = self._status_text(animated=True)
        reserved = self._texture(final, w, size, color)
        texture = self._texture(current, w, size, color)
        top = bottom - reserved.height
        self.items_anchor = (x, bottom - self.line_height)
        self.renderer.draw_texture(
            texture, (x, top, texture.width, texture.height),
        )
        return reserved.height

    def _side(  # ruff: ignore[too-many-locals]
        self,
        name: str,
        roll: Roll | None,
        skill: int,
        stamina: tuple[float, int],
        rect: Rect,
    ) -> tuple[list[Piece], float]:
        x, y, w, size = rect
        width = round(w)
        p = self.palette
        elapsed = self._round_time() or 0.0
        pieces: list[Piece] = []
        title = self._texture(name, width, round(size), p.text)
        pieces.append(Piece(title, (x, y, title.width, title.height)))
        y += title.height + 4
        value, limit = stamina
        bar_h = max(self.line_height // 3, 6)
        pieces.append(Piece(None, (x, y, w, bar_h), rgba(p.muted, 0.35)))
        ratio = clamp(value / limit) if limit else 0.0
        pieces.append(Piece(None, (x, y, w * ratio, bar_h), rgba(p.stamina)))
        y += bar_h + 4
        rows = [FIGHT_BAR.format(value=round(value), limit=limit)]
        if roll is None:
            dice = f"{FIGHT_UNKNOWN} + {FIGHT_UNKNOWN}"
            total = FIGHT_UNKNOWN
        elif self.rolling:
            faces = flicker_dice(roll, elapsed, len(name))
            dice = " + ".join(str(face) for face in faces)
            total = FIGHT_UNKNOWN
        else:
            dice = " + ".join(str(face) for face in roll.dice)
            total = str(roll.total)
        rows.extend(
            (
                FIGHT_DICE.format(dice=dice),
                FIGHT_SKILL.format(skill=skill),
                FIGHT_POWER.format(total=total),
            ),
        )
        for row in rows:
            texture = self._texture(row, width, round(size), p.text)
            rect = (x, y, texture.width, texture.height)
            pieces.append(Piece(texture, rect))
            y += texture.height
        return pieces, y

    def _fight_pieces(  # ruff: ignore[too-many-locals]
        self, w: int, size: int, top: int,
    ) -> tuple[list[Piece], int]:
        fight = self.fight
        if fight is None or not self.revealed:
            return [], top
        p = self.palette
        pieces: list[Piece] = []
        y = top
        title = FIGHT_TITLE
        if fight.rounds:
            number = FIGHT_ROUND.format(number=len(fight.rounds))
            title = f"{FIGHT_TITLE}{STATS_SEPARATOR}{number}"
        heading = self._texture(title, w, size, p.bad)
        pieces.append(Piece(heading, (0, y, heading.width, heading.height)))
        y += heading.height
        legend = self._texture(FIGHT_LEGEND, w, size, p.muted)
        pieces.append(Piece(legend, (0, y, legend.width, legend.height)))
        y += legend.height + self.line_height // 2
        gap = self.line_height
        column = (w - gap) / 2
        attack = fight.rounds[-1] if fight.rounds else None
        player_value, enemy_value = self._shown_staminas()
        character = self.game.character
        left, left_bottom = self._side(
            f"[good]{PLAYER_LABEL}[/]",
            None if attack is None else attack.player,
            character.current.skill,
            (player_value, character.initial.stamina),
            (0, y, column, size),
        )
        right, right_bottom = self._side(
            f"[enemy]{fight.enemy.name}[/]",
            None if attack is None else attack.enemy,
            fight.enemy.skill,
            (enemy_value or 0.0, fight.enemy.stamina),
            (column + gap, y, column, size),
        )
        pieces.extend(left)
        pieces.extend(right)
        y = round(max(left_bottom, right_bottom)) + self.line_height // 2
        for line in self._outcome_lines(fight):
            texture = self._texture(line, w, size, p.text)
            rect = (0, y, texture.width, texture.height)
            pieces.append(Piece(texture, rect))
            y += texture.height
        return pieces, y + self.line_height

    def _outcome_lines(self, fight: Fight) -> list[str]:
        elapsed = self._round_time()
        if elapsed is None or not fight.rounds:
            return []
        if self.rolling:
            return [f"[muted]{FIGHT_ROLLING}[/]"]
        attack = fight.rounds[-1]
        if attack.enemy_damage:
            self._once("impact", Sound.HIT)
        elif attack.player_damage:
            self._once("impact", Sound.HURT)
        else:
            self._once("impact", Sound.CLASH)
        lines = [outcome_text(fight, attack)]
        if elapsed < ROLL_SPIN_TIME + FIGHT_OUTCOME_DELAY:
            return lines
        if self.game.character.dead:
            self._once("end", Sound.DEATH)
            lines.append(FIGHT_LOST)
        elif fight.won:
            self._once("end", Sound.VICTORY)
            lines.append(FIGHT_WON.format(enemy=fight.enemy.name))
        return lines

    def _type_sound(self, visible: int | None) -> None:
        if visible is None or visible <= self.shown:
            return
        self.shown = visible
        now = time.monotonic()
        if now - self.typed_at >= TYPE_SOUND_GAP:
            self.typed_at = now
            self._sound(Sound.TYPE)

    def _draw_text(  # ruff: ignore[too-many-locals]
        self, x: int, y: int, w: int, h: int, size: int,
    ) -> None:
        self.line_height = self.text.font(size).get_linesize()
        marker = self._texture(STORY_MARKER, w, size, self.palette.selected)
        indent = self.text.font(size).size(STORY_MARKER + " ")[0]
        visible = self._visible_count()
        self._type_sound(visible)
        body = self._texture(
            self.page.text, w, size, self.palette.text, visible,
        )
        choices = self._choice_textures(max(w - indent, 1), size)

        offsets: list[int] = []
        pieces, cursor = self._fight_pieces(
            w, size, body.height + self.line_height,
        )
        for texture in choices:
            offsets.append(cursor)
            cursor += texture.height + self.line_height // 2
        content_height = cursor - self.line_height // 2

        self.max_scroll = max(content_height - h, 0)
        if self.reveal_selected and choices:
            top = offsets[self.selected]
            bottom = top + choices[self.selected].height
            self.scroll_offset = min(max(self.scroll_offset, bottom - h), top)
            self.reveal_selected = False
        self.scroll_offset = min(max(self.scroll_offset, 0.0), self.max_scroll)
        origin = y - round(self.scroll_offset)

        self.panel = (x, y, w, h)
        self.renderer.clip((x, y, w, h))
        self.renderer.draw_texture(
            body, (x, origin, body.width, body.height),
        )
        for piece in pieces:
            px, py, pw, ph = piece.rect
            rect = (x + px, origin + py, pw, ph)
            if piece.texture is None:
                self.renderer.draw_rect(piece.color, rect)
            else:
                self.renderer.draw_texture(piece.texture, rect, piece.color)
        self.hit_rects = []
        rows = enumerate(zip(choices, offsets, strict=True))
        for index, (texture, offset) in rows:
            top = origin + offset
            self.renderer.draw_texture(
                texture, (x + indent, top, texture.width, texture.height),
            )
            if index == self.selected:
                self.renderer.draw_texture(
                    marker, (x, top, marker.width, marker.height),
                )
            self.hit_rects.append(
                (
                    x,
                    top - self.line_height / 4,
                    w,
                    texture.height + self.line_height / 2,
                ),
            )
        self.renderer.clip(None)

    @override
    def draw(self, width: int, height: int) -> None:  # ruff: ignore[too-many-locals]
        palette = self.palette
        self.renderer.clear(palette.background)

        half = width // 2
        self.renderer.draw_rect(palette.panel, (half, 0, width - half, height))
        self.renderer.draw_rect(palette.divider, (half - 1, 0, 2, height))

        margin = max(24, width // 32)
        scale = TEXT_SIZE_SCALES[self.game.settings.text_size]
        size = min(
            max(round(height / STORY_TEXT_LINES * scale), STORY_MIN_FONT_SIZE),
            STORY_MAX_FONT_SIZE,
        )
        self.font_size = size

        pad = max(16, height // 20)
        self._draw_image(pad, pad, half - 2 * pad, height - 2 * pad)

        text_w = max(width - half - 2 * margin, 1)
        left = half + margin
        status_h = self._draw_status(left, height - margin, text_w, size)
        rule_y = height - margin - status_h - margin // 2
        self.renderer.draw_rect(palette.divider, (left, rule_y, text_w, 2))
        text_h = max(rule_y - 2 * margin + margin // 2, 1)
        self._draw_text(half + margin, margin, text_w, text_h, size)
        self._draw_loot()
        age = time.monotonic() - self.page_started
        fade = 1 - clamp(age / PAGE_FADE_TIME)
        if fade > 0:
            red, green, blue, _ = palette.background
            self.renderer.draw_rect(
                (red, green, blue, fade), (0, 0, width, height),
            )
        self._release_unused()

    @override
    def release(self) -> None:
        self.hands.release()
        self.sword_hands.release()
        self.slash.release()
        self.image_texture.release()
        for texture in self.textures.values():
            texture.release()
