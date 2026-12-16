# Halállabirintus

Magyar nyelvű, lapozós kalandjáték asztali gépre. Minden oldalon egy
illusztráció, a történet szövege és számozott választási lehetőségek vannak,
amelyek más oldalakra vezetnek.

## Követelmények

- 64 bites Linux vagy Windows
- OpenGL 3.3 core profile-t támogató videokártya-meghajtó
- internetkapcsolat az első indításkor

A Python 3.15-öt (a `.python-version` fájlban rögzítve) és az
[uv](https://docs.astral.sh/uv/)-t az indítófájl tölti le. A `glcontext` a 3.2
alatti változatra van rögzítve, mert a 3.2.0-hoz nincs Python 3.15-ös kerék;
így semmit nem kell forrásból fordítani.

## Futtatás

A legegyszerűbb az indítófájl: Linuxon a `play.sh`, Windowson a `play.bat`
(dupla kattintással is indítható).

```bash
./play.sh
```

Ha nincs telepítve az uv, az indítófájl a hivatalos telepítővel letölti a
projekt `.local/uv` mappájába, a shell beállításaid módosítása nélkül. Ezután
az uv letölti a Python 3.15-öt és a játék csomagjait (a fejlesztői eszközök
nélkül, az `uv.lock` szerinti változatokat), majd elindul a játék. Az első
indítás egy-két percig tart. Linuxon a letöltéshez `curl` vagy `wget` kell.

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

Kontrollerrel (Xbox, PlayStation, Steam Controller stb.):

| Művelet                 | Kontroller                                  |
| ----------------------- | ------------------------------------------- |
| Kijelölés mozgatása     | D-pad vagy bal kar                          |
| Beállítás módosítása    | D-pad vagy bal kar balra / jobbra           |
| Kiválasztás             | **A** vagy **Start**                        |
| Vissza                  | **B** vagy **Back**                         |
| A szöveg görgetése      | Jobb kar                                    |

A Steam Controller akkor működik kontrollerként, ha fut a Steam (a játékot
érdemes nem Steames játékként felvenni és onnan indítani); Steam nélkül
billentyűzetként és egérként működik.

A billentyűkiosztás a `src/death_labyrinth/vendor/glfw.py`, a kontrolleré a
`src/death_labyrinth/gamepad.py` fájlban van.

## Mentés

A játék minden lapozáskor automatikusan ment a `.local/save.json` fájlba. Ha
kilépsz, a főmenü **LOAD GAME** pontjával ott folytathatod, ahol abbahagytad;
harc közben kilépve a harc újrakezdődik. Ha nincs mentés, a menüpont szürkén
**NO SAVED GAME** feliratot mutat, és nem választható. Ha meghalsz, a mentés
törlődik.

## Achievementek

A főmenü **ACHIEVEMENTS** pontja mutatja mind a 8 achievementet: a
megszerzettek `[X]` jellel és fehéren, a többi szürkén látszik. A **RESET ALL**
másodszori megnyomásra mindet törli, a Steamen is. A megszerzett achievementek
a `.local/achievements.json` fájlban vannak, így Steam nélkül is megmaradnak.

## Beállítások

A főmenü **SETTINGS** pontjában:

- **Téma**: Dungeon, Parchment, Night vagy Blood színek a történet képernyőjén.
- **Nagy kontraszt**: fekete háttér, fehér szöveg és sárga kijelölés a
  történetben és a menükben, a képernyőeffektek nélkül.
- **Teljes képernyő**: az elsődleges monitoron.
- **Szövegméret**: kicsi, közepes vagy nagy történetszöveg.
- **VSync**.
- **Szövegsebesség**: azonnali, gyors vagy lassú. Gyors és lassú módban az
  oldal szövege szavanként jelenik meg, a választások pedig csak a teljes
  szöveg után.
- **Zene** és **Hangok**: a zene és a hangeffektek hangereje.

Egy értéket a <kbd>←</kbd> <kbd>→</kbd>, <kbd>A</kbd> <kbd>D</kbd>,
<kbd>Enter</kbd> gombbal vagy kattintással lehet módosítani. Minden változás
azonnal mentődik a projektmappa `.local/settings.json` fájljába, amelyet a git
figyelmen kívül hagy. Az alapértékek visszaállításához töröld a fájlt.

## Steam

A Steam-integráció (achievementek) nem kötelező. Az indítófájl magától
bekapcsolja, ha megtalálja a Steamworks SDK-t (a `STEAMWORKS_SDK` változóban
vagy `steamworks_sdk_*.zip` néven a Letöltések mappában); kézzel:

```bash
uv run --extra steam death-labyrinth
```

Ehhez a [steamworks-bindings](https://github.com/Schunche/steamworks-py)
csomag telepítés közben lefordul, ezért kell hozzá a Steamworks SDK és egy C++
fordító (részletek a csomag leírásában). A játék App ID-ja a
`src/death_labyrinth/steam.py` `APP_ID` értéke, jelenleg a 480 (Valve
Spacewar tesztalkalmazása); ha a Steam saját App ID-t ad át, az az erősebb.
A 480-nal a Steam kapcsolat működik, de ott nincsenek meg ezek az
achievementek. Az extra nélkül, vagy ha nem fut a Steam, a játék ugyanúgy
működik.

Az achievementeket ugyanezekkel az API-nevekkel kell létrehozni a Steamworks
partneroldalán:

| API-név       | Feltétel                                            |
| ------------- | --------------------------------------------------- |
| `START`       | Új játék indítása                                   |
| `FIRST_BLOOD` | Egy harc megnyerése                                 |
| `FLAWLESS`    | Egy harc megnyerése ÉLETERŐ-veszteség nélkül        |
| `DEATH`       | Halál harcban                                       |
| `GOLD`        | Az Aranypénz felvétele                              |
| `SLASH`       | A spórás lény elvágása karddal az 56. oldalon       |
| `EXPLORER`    | 25 különböző oldal meglátogatása                    |
| `LUCKY`       | A legnagyobb SZERENCSE (12) kidobása                |

## A történet formátuma

Az egész történet egyetlen fájl, az `assets/story.json`:

```json
{
  "start": 0,
  "items": ["Kard"],
  "pages": {
    "0": {
      "text": "Az oldal szövege…",
      "image": "0.png",
      "enemy": { "name": "Barlangi Ember", "skill": 7, "stamina": 7 },
      "choices": [
        { "label": "Tovább", "goto": 1 },
        { "label": "Ketté akarod vágni", "goto": 215, "action": "slash" },
        { "label": "Vissza a menübe", "goto": "menu" }
      ]
    }
  }
}
```

- A `start` az az oldal, amelyen a történet kezdődik.
- Az oldalak kulcsai szövegként megadott oldalszámok.
- Az `image` kötelező: egy fájl az `assets/media/images/` mappában.
- Az `items` nem kötelező: a gyökérben a kezdő tárgyak, egy oldalon az ott
  felvett tárgyak listája. Egy oldal tárgyait csak az első látogatáskor kapod
  meg.
- Az `enemy` nem kötelező: az oldalon felbukkanó ellenfél neve, ÜGYESSÉG
  (`skill`) és ÉLETERŐ (`stamina`) pontjai, pozitív egész számokként.
- Minden oldalnak legalább egy választása van. A `goto` egy másik oldal száma
  vagy `"menu"`.
- A választás `action` mezője nem kötelező. A `"slash"` értéknél lapozás előtt
  a kezed kardot ránt, és kettévágja a képen látható dolgot.

A `src/death_labyrinth/page.py` `load_story` függvénye ellenőrzi a fájlt, amikor
a menüből elindul egy történet: az ismeretlen kulcsokat, a hiányzó képeket és a
nem létező oldalakra mutató hivatkozásokat `StoryError` jelzi, amely megnevezi a
hibás bejegyzést.

## Licenc

A forráskód az [Apache License 2.0](LICENSE) alatt érhető el.

A betűtípusok, a történet szövege és az illusztrációk harmadik féltől
származnak, saját feltételekkel. A történet szövege és az illusztrációk
ismeretlen eredetűek, és **nem** tartoznak az Apache-licenc alá. A részletek a
[NOTICE](NOTICE) fájlban olvashatók.
