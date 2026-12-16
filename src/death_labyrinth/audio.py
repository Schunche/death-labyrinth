import time
from enum import StrEnum
from typing import final
lazy from pathlib import Path

import pygame

from death_labyrinth.paths import AUDIO_DIR

FREQUENCY = 44100
SAMPLE_SIZE = -16
OUTPUT_CHANNELS = 2
BUFFER_SIZE = 1024
MIXER_CHANNELS = 32
FADE_MS = 800
FADE_GUARD = 0.1
SUFFIX = ".ogg"


class Sound(StrEnum):
    MOVE = "move"
    SELECT = "select"
    BACK = "back"
    PAGE = "page"
    DICE = "dice"
    HIT = "hit"
    HURT = "hurt"
    CLASH = "clash"
    SLASH = "slash"
    COIN = "coin"
    VICTORY = "victory"
    DEATH = "death"
    TYPE = "type"


class Track(StrEnum):
    MENU = "menu"
    STORY = "story"
    FIGHT = "fight"


EXCLUSIVE: tuple[Sound, ...] = (Sound.TYPE, Sound.MOVE)
MUSIC_SLOTS = 2


def clamp(volume: float) -> float:
    return max(0.0, min(1.0, volume))


def start_mixer() -> bool:
    try:
        pygame.mixer.init(
            FREQUENCY, SAMPLE_SIZE, OUTPUT_CHANNELS, BUFFER_SIZE,
        )
    except pygame.error:
        return False
    return pygame.mixer.get_init() is not None


def load(path: Path) -> pygame.mixer.Sound | None:
    try:
        return pygame.mixer.Sound(path)
    except pygame.error, OSError:
        return None


def audio_path(name: str) -> Path:
    return AUDIO_DIR / f"{name}{SUFFIX}"


@final
class Audio:
    def __init__(self, music_volume: float, sound_volume: float) -> None:
        self.music_volume: float = clamp(music_volume)
        self.sound_volume: float = clamp(sound_volume)
        self.sounds: dict[Sound, pygame.mixer.Sound] = {}
        self.tracks: dict[Track, pygame.mixer.Sound] = {}
        self.music_channels: list[pygame.mixer.Channel] = []
        self.exclusive: dict[Sound, pygame.mixer.Channel] = {}
        self.current: Track | None = None
        self.slot: int = 0
        self.started: float = 0.0
        self.enabled: bool = start_mixer()
        if not self.enabled:
            return
        pygame.mixer.set_num_channels(MIXER_CHANNELS)
        _ = pygame.mixer.set_reserved(MUSIC_SLOTS + len(EXCLUSIVE))
        self.music_channels = [
            pygame.mixer.Channel(index) for index in range(MUSIC_SLOTS)
        ]
        self.exclusive = {
            sound: pygame.mixer.Channel(MUSIC_SLOTS + index)
            for index, sound in enumerate(EXCLUSIVE)
        }
        for sound in Sound:
            effect = load(audio_path(sound))
            if effect is not None:
                effect.set_volume(self.sound_volume)
                self.sounds[sound] = effect

    def play(self, sound: Sound) -> None:
        effect = self.sounds.get(sound)
        if effect is None:
            return
        channel = self.exclusive.get(sound)
        if channel is None:
            _ = effect.play()
        else:
            channel.play(effect)

    def music(self, track: Track | None) -> None:
        if not self.enabled or track is self.current:
            return
        self.current = track
        loop = None if track is None else self.track(track)
        self.fade_out()
        if loop is None:
            return
        self.slot = (self.slot + 1) % MUSIC_SLOTS
        self.music_channels[self.slot].play(loop, loops=-1, fade_ms=FADE_MS)
        self.started = time.monotonic()

    def fade_out(self) -> None:
        channel = self.music_channels[self.slot]
        if time.monotonic() - self.started < FADE_GUARD:
            channel.stop()
        else:
            channel.fadeout(FADE_MS)

    def track(self, track: Track) -> pygame.mixer.Sound | None:
        loop = self.tracks.get(track)
        if loop is None:
            loop = load(audio_path(track))
            if loop is None:
                return None
            loop.set_volume(self.music_volume)
            self.tracks[track] = loop
        return loop

    def set_volumes(self, music_volume: float, sound_volume: float) -> None:
        self.music_volume = clamp(music_volume)
        self.sound_volume = clamp(sound_volume)
        for loop in self.tracks.values():
            loop.set_volume(self.music_volume)
        for effect in self.sounds.values():
            effect.set_volume(self.sound_volume)

    def release(self) -> None:
        if not self.enabled:
            return
        self.enabled = False
        self.current = None
        self.sounds.clear()
        self.tracks.clear()
        self.music_channels.clear()
        self.exclusive.clear()
        pygame.mixer.stop()
        pygame.mixer.quit()
