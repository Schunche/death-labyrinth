import json
from dataclasses import dataclass
from typing import cast
lazy from pathlib import Path

import pygame

from death_labyrinth.constants import STORY_MENU_TARGET
from death_labyrinth.paths import IMAGE_DIR, STORY_PATH

NO_KEYS: frozenset[str] = frozenset()


class StoryError(ValueError):
    pass


@dataclass(frozen=True)
class Choice:
    label: str
    target: int | None


@dataclass(frozen=True)
class Page:
    number: int
    text: str
    image: pygame.Surface | None
    choices: tuple[Choice, ...]


@dataclass(frozen=True)
class PageEntry:
    text: str
    image: Path | None
    choices: tuple[Choice, ...]


@dataclass(frozen=True)
class Story:
    start: int
    pages: dict[int, PageEntry]

    def page(self, number: int) -> Page:
        entry = self.pages[number]
        image = pygame.image.load(entry.image) if entry.image else None
        return Page(number, entry.text, image, entry.choices)


def _mapping(value: object, where: str) -> dict[str, object]:
    if not isinstance(value, dict):
        msg = f"{where}: expected an object"
        raise StoryError(msg)
    return cast("dict[str, object]", value)


def _object(
    value: object,
    where: str,
    required: set[str],
    optional: frozenset[str] = NO_KEYS,
) -> dict[str, object]:
    obj = _mapping(value, where)
    if missing := required - obj.keys():
        msg = f"{where}: missing {', '.join(sorted(missing))}"
        raise StoryError(msg)
    if unknown := obj.keys() - required - optional:
        msg = f"{where}: unknown {', '.join(sorted(unknown))}"
        raise StoryError(msg)
    return obj


def _string(value: object, where: str) -> str:
    if not isinstance(value, str) or not value:
        msg = f"{where}: expected a non-empty string"
        raise StoryError(msg)
    return value


def _page_number(value: object, where: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        msg = f"{where}: expected a page number"
        raise StoryError(msg)
    return value


def _file(directory: Path, value: object, where: str) -> Path:
    path = directory / _string(value, where)
    if not path.is_file():
        msg = f"{where}: {path} does not exist"
        raise StoryError(msg)
    return path


def _choice(value: object, where: str) -> Choice:
    obj = _object(value, where, {"label", "goto"})
    goto = obj["goto"]
    target = (
        None
        if goto == STORY_MENU_TARGET
        else _page_number(goto, f"{where}.goto")
    )
    return Choice(_string(obj["label"], f"{where}.label"), target)


def _choices(value: object, where: str) -> tuple[Choice, ...]:
    if not isinstance(value, list) or not value:
        msg = f"{where}: expected a non-empty list"
        raise StoryError(msg)
    items = cast("list[object]", value)
    return tuple(
        _choice(item, f"{where}[{index}]")
        for index, item in enumerate(items)
    )


def _page(value: object, where: str) -> PageEntry:
    obj = _object(value, where, {"text", "choices"}, frozenset({"image"}))
    image = obj.get("image")
    return PageEntry(
        _string(obj["text"], f"{where}.text"),
        None if image is None else _file(IMAGE_DIR, image, f"{where}.image"),
        _choices(obj["choices"], f"{where}.choices"),
    )


def load_story(path: Path = STORY_PATH) -> Story:
    where = path.name
    try:
        data = cast("object", json.loads(path.read_text(encoding="utf-8")))
    except json.JSONDecodeError as error:
        msg = f"{where}: {error}"
        raise StoryError(msg) from error
    root = _object(data, where, {"start", "pages"})
    pages_obj = _mapping(root["pages"], f"{where}.pages")
    pages: dict[int, PageEntry] = {}
    for key, value in pages_obj.items():
        if not key.isdigit():
            msg = f"{where}.pages: {key!r} is not a page number"
            raise StoryError(msg)
        pages[int(key)] = _page(value, f"{where}.pages.{key}")

    start = _page_number(root["start"], f"{where}.start")
    targets = [
        (number, c.target)
        for number, entry in pages.items()
        for c in entry.choices
    ]
    for number, target in [(None, start), *targets]:
        if target is not None and target not in pages:
            source = f"pages.{number}" if number is not None else "start"
            msg = f"{where}.{source}: page {target} is not defined"
            raise StoryError(msg)
    return Story(start, pages)
