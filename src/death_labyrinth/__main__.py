import os

STEAM_OVERLAY = "gameoverlayrenderer"

_ = os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
if STEAM_OVERLAY in os.environ.get("LD_PRELOAD", ""):
    _ = os.environ.setdefault("PYGLFW_LIBRARY_VARIANT", "x11")

from death_labyrinth.game import Game  # ruff: ignore[module-import-not-at-top-of-file]


def main() -> None:
    Game().run()


if __name__ == "__main__":
    main()
