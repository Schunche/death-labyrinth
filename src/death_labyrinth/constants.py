Color = tuple[float, float, float, float]
RGB = tuple[int, int, int]

WINDOW_TITLE = "Halállabirintus"
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720

MIN_INTEGER_SCALE = 2

SELECTED_COLOR: RGB = (255, 204, 96)

MENU_FONT_SIZE = 16
MENU_TITLE = "HALÁLLABIRINTUS"
MENU_TITLE_CENTER = (128, 58.5)
MENU_TITLE_CAP_HEIGHT = 22
MENU_TITLE_MAX_WIDTH = 246
MENU_ITEM_X = 133
MENU_ITEM_CAP_HEIGHT = 16
MENU_ITEM_ROWS = (143.5, 191, 237.5, 284)
MENU_MARKER = ">"
MENU_MARKER_GAP = 4
MENU_TEXT_COLOR: RGB = (244, 238, 222)
MENU_DISABLED_COLOR: RGB = (128, 112, 96)
MENU_OUTLINE_COLOR: RGB = (18, 12, 10)

SETTINGS_TITLE = "SETTINGS"
SETTINGS_TITLE_CENTER = (128, 40)
SETTINGS_ITEM_X = 28
SETTINGS_ROW_TOP = 84
SETTINGS_ROW_STEP = 24
SETTINGS_ITEM_CAP_HEIGHT = 10

STORY_MENU_TARGET = "menu"
STORY_MARKER = ">"
STORY_TEXT_LINES = 32
STORY_MIN_FONT_SIZE = 14
STORY_MAX_FONT_SIZE = 48
STORY_SPACE_PAUSE = 2.0
STORY_STOP_PAUSE = 10.0
STORY_STOPS = ",.;:!?…"

DIE_SIDES = 6
SKILL_DICE = 1
SKILL_BONUS = 6
STAMINA_DICE = 2
STAMINA_BONUS = 12
LUCK_DICE = 1
LUCK_BONUS = 6
SKILL_LABEL = "ÜGYESSÉG"
STAMINA_LABEL = "ÉLETERŐ"
LUCK_LABEL = "SZERENCSE"
PLAYER_LABEL = "Te"
ITEMS_LABEL = "Tárgyak"
ITEMS_EMPTY = "nincs"
ITEM_UNIT = "db"
ROLL_PENDING = "?"
ROLL_SPIN_TIME = 0.6
ROLL_SHOW_TIME = 0.5
ROLL_FLICKER_TIME = 0.07
STATS_SEPARATOR = " · "
ATTACK_DICE = 2
ATTACK_DAMAGE = 2
FIGHT_TITLE = "HARC"
FIGHT_LEGEND = "Támadóerő = két kocka + ÜGYESSÉG. Akinek nagyobb a támadóereje, az 2 ÉLETERŐT sebez a másikon."  # ruff: ignore[line-too-long]
FIGHT_ROUND = "{number}. kör"
FIGHT_ROLLING = "Dobás…"
FIGHT_DICE = "Dobás: {dice}"
FIGHT_SKILL = "+ [skill]ÜGYESSÉG[/]: {skill}"
FIGHT_POWER = "= Támadóerő: [gold]{total}[/]"
FIGHT_BAR = "[stamina]ÉLETERŐ[/] {value}/{limit}"
FIGHT_UNKNOWN = "?"
FIGHT_HIT = "{player} > {enemy}: [good]Találat![/] [enemy]{name}[/]: [bad]-{damage} ÉLETERŐ[/]"  # ruff: ignore[line-too-long]
FIGHT_WOUNDED = "{player} < {enemy}: [enemy]{name}[/] [bad]megsebzett! Te: -{damage} ÉLETERŐ[/]"  # ruff: ignore[line-too-long]
FIGHT_TIE = "{player} = {enemy}: egyenlő erő, senki nem sebzett."
FIGHT_WON = "[good]Győztél![/] [enemy]{enemy}[/] legyőzve."
FIGHT_LOST = "[bad]Meghaltál. A kalandod itt véget ér.[/]"
ATTACK_LABEL = "Támadás"
DEATH_CHOICE = "Vissza a főmenübe"
LOOT_TEXT = "+{count} {name}"
FIGHT_HIT_TIME = 0.45
FIGHT_SHAKE = 0.03
FIGHT_LUNGE = 0.12
FIGHT_DRAIN_TIME = 0.5
FIGHT_OUTCOME_DELAY = 0.6
FIGHT_FLOAT_TIME = 1.0
LOOT_DELAY = 0.3
LOOT_POP_TIME = 0.25
LOOT_HOLD_TIME = 0.6
LOOT_FLY_TIME = 0.6
LOOT_GLOW_TIME = 1.2
SLASH_RISE_TIME = 0.3
SLASH_SWING_TIME = 0.3
SLASH_TOTAL_TIME = 1.5
PAGE_FADE_TIME = 0.35
TYPE_SOUND_GAP = 0.06
EXPLORER_PAGES = 25
GOLD_ITEM = "Aranypénz"
