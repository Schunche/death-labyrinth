# Halállabirintus

A Hungarian-language, choose-your-path text adventure for the desktop. Each
page shows an illustration next to the story text and a list of numbered
choices that lead to other pages. Rendering uses OpenGL through
[moderngl](https://github.com/moderngl/moderngl) and
[GLFW](https://www.glfw.org/); images and text are drawn with
[pygame-ce](https://pyga.me/).

[Magyarul lent ↓](#magyarul)

## Requirements

- Python 3.15 (pinned in `.python-version`)
- [uv](https://docs.astral.sh/uv/)
- A graphics driver with OpenGL 3.3 core profile support

## Running

```bash
uv run death-labyrinth
```

uv creates the virtual environment and installs the dependencies on the first
run.

## Controls

| Action                 | Keys / mouse                                  |
| ---------------------- | --------------------------------------------- |
| Move the selection     | <kbd>↑</kbd> <kbd>↓</kbd> or <kbd>W</kbd> <kbd>S</kbd> |
| Change a setting       | <kbd>←</kbd> <kbd>→</kbd> or <kbd>A</kbd> <kbd>D</kbd> |
| Confirm                | <kbd>Enter</kbd>, keypad <kbd>Enter</kbd> or <kbd>Space</kbd> |
| Pick choice 1–9        | <kbd>1</kbd>–<kbd>9</kbd> on the number row or keypad |
| Select / activate      | Hover / left click                            |
| Scroll the story text  | Mouse wheel                                   |
| Show the whole page    | Confirm, a number key or a click while the text appears |
| Back to the menu       | <kbd>Esc</kbd> in the story or settings       |
| Quit                   | <kbd>Esc</kbd> in the menu, or **QUIT**        |

Key bindings live in `src/death_labyrinth/vendor/glfw.py`.

## Settings

**SETTINGS** in the main menu has:

- **Theme**: Dungeon, Parchment, Night or Blood colours for the story screen.
- **High contrast**: black background, white text and a yellow selection, in
  the story and the menus.
- **Fullscreen**: on the primary monitor.
- **Text size**: Small, Medium or Large story text.
- **VSync**.
- **Text speed**: Instant, Fast or Slow. Fast and Slow reveal the page text
  word by word, and the choices appear once it is all shown.

Change a value with <kbd>←</kbd> <kbd>→</kbd>, <kbd>A</kbd> <kbd>D</kbd>,
<kbd>Enter</kbd> or a click. Every change is saved at once to
`.local/settings.json` in the project folder, which git ignores. Delete the file
to go back to the defaults.

## Story format

The whole story is a single file, `assets/story.json`:

```json
{
  "start": 0,
  "pages": {
    "0": {
      "text": "Page text…",
      "image": "0.png",
      "choices": [
        { "label": "Go on", "goto": 1 },
        { "label": "Back to the menu", "goto": "menu" }
      ]
    }
  }
}
```

- `start` is the page the story opens on.
- Page keys are page numbers written as strings.
- `image` is optional and names a file in `assets/media/images/`.
- Every page needs at least one choice. `goto` is another page number or
  `"menu"`.

`load_story` in `src/death_labyrinth/page.py` validates the file when a story is
started from the menu: unknown keys, missing images and links to pages that don't exist are
reported as a `StoryError` that names the offending entry.

## Project layout

```
assets/
  fonts/           bundled fonts, each with its license
  media/images/    menu art and page illustrations
  story.json       the story
src/death_labyrinth/
  __init__.py      entry point (death-labyrinth script)
  game.py          game loop, input dispatch, scene switching
  window.py        GLFW window and input callbacks
  renderer.py      OpenGL textured-quad renderer
  text.py          font loading, text and label rendering
  layout.py        fit-to-area scaling helpers
  scene.py         Scene base class and the interface scenes use
  art_menu.py      shared code for the menus drawn over the menu art
  menu.py          main menu
  settings_scene.py settings screen
  settings.py      settings model, loading and saving
  themes.py        colour palettes for each theme and high contrast
  story.py         story pages and choices
  page.py          story.json loading and validation
  paths.py         asset paths
  constants.py     window, layout and colour settings
  vendor/glfw.py   key bindings
tests/             pytest tests for the story loader, text and settings
```

## Development

Install the development tools:

```bash
uv sync
```

The development tools are in the `dev` dependency group, which uv installs by
default.

The code is checked with five tools at their strictest settings. They are
configured in `pyproject.toml`, except pyright, which reads `pyright.json`
because basedpyright refuses a `pyproject.toml` that has settings for both.
`Any` is not allowed anywhere, and imports must be absolute.

```bash
uv run basedpyright
```

```bash
uv run pyright -p pyright.json
```

```bash
uv run mypy
```

```bash
uv run ty check
```

```bash
uv run ruff check src tests
```

Run the tests:

```bash
uv run pytest
```

GitHub Actions runs basedpyright, pyright, mypy, ty, ruff and pytest on every
push to `master` and on pull requests (`.github/workflows/`).

## Status

Early work in progress. In the main menu, **LOAD GAME** is shown but disabled
until saving exists.

## License

The source code is licensed under the [Apache License 2.0](LICENSE).

The fonts, story text and illustrations are third-party material with their
own terms. The story text and illustrations are of unknown origin and are
**not** covered by the Apache license. See [NOTICE](NOTICE) for details.

---

## Magyarul

A **Halállabirintus** egy magyar nyelvű, lapozós kalandjáték asztali gépre.
Minden oldalon egy illusztráció, a történet szövege és számozott választási
lehetőségek vannak, amelyek más oldalakra vezetnek.

### Futtatás

Kell hozzá Python 3.15, [uv](https://docs.astral.sh/uv/) és OpenGL
3.3-at támogató videokártya-meghajtó.

```bash
uv run death-labyrinth
```

### Irányítás

- <kbd>↑</kbd> <kbd>↓</kbd> vagy <kbd>W</kbd> <kbd>S</kbd>: kijelölés mozgatása
- <kbd>←</kbd> <kbd>→</kbd> vagy <kbd>A</kbd> <kbd>D</kbd>: beállítás módosítása
- <kbd>Enter</kbd> vagy <kbd>Szóköz</kbd>: kiválasztás
- <kbd>1</kbd>–<kbd>9</kbd>: a megfelelő számú választás
- Egér: rámutatás és kattintás a választáshoz, görgő a szöveg görgetéséhez
- <kbd>Esc</kbd>: a történetből és a beállításokból vissza a menübe, a
  menüből kilépés

### Beállítások

A főmenü **SETTINGS** pontjában választható a téma (Dungeon, Parchment, Night,
Blood), a nagy kontrasztú mód, a teljes képernyő, a szövegméret, a VSync és a
szöveg megjelenési sebessége. Lassú vagy gyors megjelenésnél a választások a
teljes szöveg után jelennek meg; <kbd>Enter</kbd>, számgomb vagy kattintás
azonnal megmutatja az egészet. A beállítások a projekt `.local/settings.json`
fájljába mentődnek.

### Licenc

A forráskód az [Apache License 2.0](LICENSE) alatt érhető el. A betűtípusokra
a saját licencük vonatkozik. A történet szövege és az illusztrációk
ismeretlen eredetűek, és nem tartoznak az Apache-licenc alá. A részletek a
[NOTICE](NOTICE) fájlban olvashatók.
