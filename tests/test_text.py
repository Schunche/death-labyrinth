import itertools

import pytest

from death_labyrinth.text import TextRenderer


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("", []),
        ("egy", ["egy"]),
        ("egy\n\nkettő", ["egy", "kettő"]),
        ("egy\n   \nkettő", ["egy", "kettő"]),
        ("egy\nkét  sor", ["egy két sor"]),
        ("\n\negy\n\n\n\nkettő\n\n", ["egy", "kettő"]),
    ],
)
def test_paragraphs(text: str, expected: list[str]) -> None:
    assert TextRenderer.paragraphs(text) == expected


def test_reveal_times_pause_longer_at_spaces_and_stops() -> None:
    times = TextRenderer.reveal_times("a c,d.\n\ne")
    gaps = [b - a for a, b in itertools.pairwise(times)]
    letter, space, _, comma, _, stop = gaps
    assert letter < space < comma
    assert comma == stop
    assert len(times) == len("a c,d.e")


def test_wrap_keeps_every_character_in_place() -> None:
    font = TextRenderer().font(16)
    paragraph = "egy kettő három négy öt hat hét nyolc kilenc tíz"
    lines = TextRenderer.wrap(paragraph, font, 120)
    assert len(lines) > 1
    for start, line in lines:
        assert paragraph[start : start + len(line)] == line
        assert font.size(line)[0] <= 120
