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
