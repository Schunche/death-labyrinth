import os

_ = os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

from death_labyrinth.game import Game  # ruff: ignore[module-import-not-at-top-of-file]


def main() -> None:
    Game().run()


if __name__ == "__main__":
    main()
