# Halállabirintus

Magyar nyelvű, lapozós kalandjáték asztali gépre. Minden oldalon egy
illusztráció, a történet szövege és számozott választási lehetőségek vannak,
amelyek más oldalakra vezetnek. A megjelenítés OpenGL-lel történik a
[moderngl](https://github.com/moderngl/moderngl) és a
[GLFW](https://www.glfw.org/) segítségével; a képeket és a szöveget a
[pygame-ce](https://pyga.me/) rajzolja.

## Követelmények

- Python 3.15 (a `.python-version` fájlban rögzítve)
- [uv](https://docs.astral.sh/uv/)
- OpenGL 3.3 core profile-t támogató videokártya-meghajtó

## Futtatás

```bash
uv run death-labyrinth
```

vagy

```bash
uv run python -m death_labyrinth
```

Az első futtatáskor az uv létrehozza a virtuális környezetet és telepíti a
függőségeket.

## Irányítás

| Művelet                     | Billentyű / egér                              |
| --------------------------- | --------------------------------------------- |
| Kijelölés mozgatása         | <kbd>↑</kbd> <kbd>↓</kbd> vagy <kbd>W</kbd> <kbd>S</kbd> |
| Beállítás módosítása        | <kbd>←</kbd> <kbd>→</kbd> vagy <kbd>A</kbd> <kbd>D</kbd> |
| Kiválasztás                 | <kbd>Enter</kbd>, numerikus <kbd>Enter</kbd> vagy <kbd>Szóköz</kbd> |
| 1–9. választás              | <kbd>1</kbd>–<kbd>9</kbd> a számsoron vagy a numerikus billentyűzeten |
| Kijelölés / kiválasztás     | Rámutatás / bal kattintás                     |
| A szöveg görgetése          | Egérgörgő                                     |
| Az egész oldal megjelenítése | Kiválasztás, számgomb vagy kattintás, amíg a szöveg megjelenik |
| Vissza a menübe             | <kbd>Esc</kbd> a történetben vagy a beállításokban |
| Kilépés                     | <kbd>Esc</kbd> a menüben, vagy **QUIT**       |

A billentyűkiosztás a `src/death_labyrinth/vendor/glfw.py` fájlban van.

## Beállítások

A főmenü **SETTINGS** pontjában:

- **Téma**: Dungeon, Parchment, Night vagy Blood színek a történet képernyőjén.
- **Nagy kontraszt**: fekete háttér, fehér szöveg és sárga kijelölés a
  történetben és a menükben.
- **Teljes képernyő**: az elsődleges monitoron.
- **Szövegméret**: kicsi, közepes vagy nagy történetszöveg.
- **VSync**.
- **Szövegsebesség**: azonnali, gyors vagy lassú. Gyors és lassú módban az
  oldal szövege szavanként jelenik meg, a választások pedig csak a teljes
  szöveg után.

Egy értéket a <kbd>←</kbd> <kbd>→</kbd>, <kbd>A</kbd> <kbd>D</kbd>,
<kbd>Enter</kbd> gombbal vagy kattintással lehet módosítani. Minden változás
azonnal mentődik a projektmappa `.local/settings.json` fájljába, amelyet a git
figyelmen kívül hagy. Az alapértékek visszaállításához töröld a fájlt.

## A történet formátuma

Az egész történet egyetlen fájl, az `assets/story.json`:

```json
{
  "start": 0,
  "pages": {
    "0": {
      "text": "Az oldal szövege…",
      "image": "0.png",
      "choices": [
        { "label": "Tovább", "goto": 1 },
        { "label": "Vissza a menübe", "goto": "menu" }
      ]
    }
  }
}
```

- A `start` az az oldal, amelyen a történet kezdődik.
- Az oldalak kulcsai szövegként megadott oldalszámok.
- Az `image` nem kötelező; egy fájlt nevez meg az `assets/media/images/`
  mappában.
- Minden oldalnak legalább egy választása van. A `goto` egy másik oldal száma
  vagy `"menu"`.

A `src/death_labyrinth/page.py` `load_story` függvénye ellenőrzi a fájlt, amikor
a menüből elindul egy történet: az ismeretlen kulcsokat, a hiányzó képeket és a
nem létező oldalakra mutató hivatkozásokat `StoryError` jelzi, amely megnevezi a
hibás bejegyzést.

## A projekt felépítése

```
assets/
  fonts/            betűtípusok, mindegyik a saját licencével
  media/images/     menükép és oldalillusztrációk
  story.json        a történet
src/death_labyrinth/
  __main__.py       belépési pont (death-labyrinth parancs,
                    python -m death_labyrinth)
  game.py           játékciklus, bemenetkezelés, jelenetváltás
  window.py         GLFW ablak és bemeneti visszahívások
  renderer.py       OpenGL textúrázott négyszög-renderelő
  text.py           betűtípusok, szöveg- és feliratrajzolás
  layout.py         területre illesztő méretezés
  scene.py          a Scene alaposztály és a jelenetek felülete
  art_menu.py       a menükép fölé rajzolt menük közös kódja
  menu.py           főmenü
  settings_scene.py beállítások képernyő
  settings.py       beállítások modellje, betöltése és mentése
  themes.py         színpaletták témánként és nagy kontraszthoz
  story.py          a történet oldalai és választásai
  page.py           a story.json betöltése és ellenőrzése
  paths.py          fájlútvonalak
  constants.py      ablak-, elrendezés- és színbeállítások
  vendor/glfw.py    billentyűkiosztás
tests/              pytest tesztek a történetbetöltőhöz, a szöveghez és a
                    beállításokhoz
```

## Fejlesztés

A fejlesztői eszközök telepítése:

```bash
uv sync
```

A fejlesztői eszközök a `dev` függőségcsoportban vannak, ezt az uv
alapértelmezésként telepíti.

A kódot öt eszköz ellenőrzi a legszigorúbb beállításokkal. A beállításaik a
`pyproject.toml` fájlban vannak, kivéve a pyrightot, amely a `pyright.json`
fájlt olvassa, mert a basedpyright nem fogad el olyan `pyproject.toml`-t,
amelyben mindkettőnek van beállítása. Az `Any` sehol sem megengedett, és csak
abszolút importok használhatók.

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

A tesztek futtatása:

```bash
uv run pytest
```

A GitHub Actions minden `master`-re történő pushnál és pull requestnél
lefuttatja a basedpyrightot, a pyrightot, a mypyt, a ty-t, a ruffot és a
pytestet (`.github/workflows/`).

## Állapot

Korai fejlesztési fázis. A főmenüben a **LOAD GAME** látható, de a mentés
elkészültéig nem választható.

## Licenc

A forráskód az [Apache License 2.0](LICENSE) alatt érhető el.

A betűtípusok, a történet szövege és az illusztrációk harmadik féltől
származnak, saját feltételekkel. A történet szövege és az illusztrációk
ismeretlen eredetűek, és **nem** tartoznak az Apache-licenc alá. A részletek a
[NOTICE](NOTICE) fájlban olvashatók.
