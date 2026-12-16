import json
lazy from pathlib import Path

import pytest

from death_labyrinth.page import StoryError, load_story

IMAGE = "56.png"


def page(goto: object = 1, **extra: object) -> dict[str, object]:
    return {
        "text": "Szöveg",
        "choices": [{"label": "Tovább", "goto": goto}],
        **extra,
    }


def story(**overrides: object) -> dict[str, object]:
    data: dict[str, object] = {
        "start": 0,
        "pages": {"0": page(1), "1": page("menu", image=IMAGE)},
    }
    data.update(overrides)
    return data


def write(tmp_path: Path, data: object) -> Path:
    path = tmp_path / "story.json"
    _ = path.write_text(json.dumps(data), encoding="utf-8")
    return path


def test_valid_story(tmp_path: Path) -> None:
    loaded = load_story(write(tmp_path, story()))
    assert loaded.start == 0
    assert sorted(loaded.pages) == [0, 1]
    assert loaded.pages[0].image is None
    assert loaded.pages[0].choices[0].target == 1
    assert loaded.pages[1].choices[0].target is None
    image = loaded.pages[1].image
    assert image is not None
    assert image.name == IMAGE


def test_real_story_loads() -> None:
    loaded = load_story()
    assert loaded.start in loaded.pages


def test_broken_json(tmp_path: Path) -> None:
    path = tmp_path / "story.json"
    _ = path.write_text("{", encoding="utf-8")
    with pytest.raises(StoryError, match=r"story\.json"):
        _ = load_story(path)


@pytest.mark.parametrize(
    ("data", "message"),
    [
        ({"pages": {}}, "missing start"),
        (story(extra=1), "unknown extra"),
        (story(pages=[]), "expected an object"),
        (story(pages={"0": page(goto=True)}), "expected a page number"),
        (story(pages={"0": page(goto="1")}), "expected a page number"),
        (
            story(pages={"0": {"text": "Szöveg", "choices": []}}),
            "expected a non-empty list",
        ),
        (
            story(pages={"0": {"text": "", "choices": []}}),
            "expected a non-empty string",
        ),
        (
            story(pages={"0": page(0, image="missing.png")}),
            "does not exist",
        ),
        (story(pages={"0": page(9)}), "page 9 is not defined"),
        (story(start=5, pages={"0": page(0)}), "page 5 is not defined"),
        (story(pages={"zero": page(0)}), "'zero' is not a page number"),
        (
            story(pages={"0": {"text": "Szöveg", "choices": [{"goto": 0}]}}),
            "missing label",
        ),
    ],
)
def test_invalid_story(
    tmp_path: Path, data: dict[str, object], message: str,
) -> None:
    with pytest.raises(StoryError, match=message):
        _ = load_story(write(tmp_path, data))
