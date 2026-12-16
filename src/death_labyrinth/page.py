import json
from dataclasses import dataclass
from enum import StrEnum
from typing import cast
lazy from pathlib import Path

import pygame

from death_labyrinth.character import Enemy
from death_labyrinth.constants import STORY_MENU_TARGET
from death_labyrinth.paths import IMAGE_DIR, STORY_PATH

NO_KEYS: frozenset[str] = frozenset()


class StoryError(ValueError):
    pass


class ChoiceAction(StrEnum):
    SLASH = "slash"


@dataclass(frozen=True)
class Choice:
    label: str
    target: int | None
    action: ChoiceAction | None = None


@dataclass(frozen=True)
class Page:
    number: int
    text: str
    image: pygame.Surface
    choices: tuple[Choice, ...]
    enemy: Enemy | None
    items: tuple[str, ...]


@dataclass(frozen=True)
class PageEntry:
    text: str
    image: Path
    choices: tuple[Choice, ...]
    enemy: Enemy | None
    items: tuple[str, ...]


@dataclass(frozen=True)
class Story:
    start: int
    pages: dict[int, PageEntry]
    items: tuple[str, ...]

    def page(self, number: int) -> Page:
        entry = self.pages[number]
        return Page(
            number,
            entry.text,
            pygame.image.load(entry.image),
            entry.choices,
            entry.enemy,
            entry.items,
        )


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


def _positive(value: object, where: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        msg = f"{where}: expected a positive whole number"
        raise StoryError(msg)
    return value


def _enemy(value: object, where: str) -> Enemy:
    obj = _object(value, where, {"name", "skill", "stamina"})
    return Enemy(
        _string(obj["name"], f"{where}.name"),
        _positive(obj["skill"], f"{where}.skill"),
        _positive(obj["stamina"], f"{where}.stamina"),
    )


def _items(value: object, where: str) -> tuple[str, ...]:
    if not isinstance(value, list):
        msg = f"{where}: expected a list"
        raise StoryError(msg)
    items = cast("list[object]", value)
    return tuple(
        _string(item, f"{where}[{index}]") for index, item in enumerate(items)
    )


def _file(directory: Path, value: object, where: str) -> Path:
    path = directory / _string(value, where)
    if not path.is_file():
        msg = f"{where}: {path} does not exist"
        raise StoryError(msg)
    return path


def _action(value: object, where: str) -> ChoiceAction:
    if not isinstance(value, str) or value not in ChoiceAction:
        names = ", ".join(action.value for action in ChoiceAction)
        msg = f"{where}: expected one of {names}"
        raise StoryError(msg)
    return ChoiceAction(value)


def _choice(value: object, where: str) -> Choice:
    obj = _object(value, where, {"label", "goto"}, frozenset({"action"}))
    goto = obj["goto"]
    target = (
        None
        if goto == STORY_MENU_TARGET
        else _page_number(goto, f"{where}.goto")
    )
    action = obj.get("action")
    return Choice(
        _string(obj["label"], f"{where}.label"),
        target,
        None if action is None else _action(action, f"{where}.action"),
    )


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
    obj = _object(
        value,
        where,
        {"text", "image", "choices"},
        frozenset({"enemy", "items"}),
    )
    enemy = obj.get("enemy")
    return PageEntry(
        _string(obj["text"], f"{where}.text"),
        _file(IMAGE_DIR, obj["image"], f"{where}.image"),
        _choices(obj["choices"], f"{where}.choices"),
        None if enemy is None else _enemy(enemy, f"{where}.enemy"),
        _items(obj.get("items", []), f"{where}.items"),
    )


def load_story(path: Path = STORY_PATH) -> Story:
    where = path.name
    try:
        data = cast("object", json.loads(path.read_text(encoding="utf-8")))
    except json.JSONDecodeError as error:
        msg = f"{where}: {error}"
        raise StoryError(msg) from error
    root = _object(data, where, {"start", "pages"}, frozenset({"items"}))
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
    return Story(start, pages, _items(root.get("items", []), f"{where}.items"))
