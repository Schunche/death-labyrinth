from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ASSETS = PROJECT_ROOT / "assets"
IMAGE_DIR = ASSETS / "media" / "images"
AUDIO_DIR = ASSETS / "media" / "audio"
FONT_DIR = ASSETS / "fonts"
FONT_PATH = FONT_DIR / "Special_Elite" / "SpecialElite-Regular.ttf"
PIXEL_FONT_PATH = (
    FONT_DIR / "PxPlus_ToshibaTxL1" / "PxPlus_ToshibaTxL1_8x16.ttf"
)
MENU_IMAGE = IMAGE_DIR / "menu.png"
HANDS_IMAGE = IMAGE_DIR / "hands.png"
SWORD_HANDS_IMAGE = IMAGE_DIR / "hands_with_sword.png"
STORY_PATH = ASSETS / "story.json"
SETTINGS_PATH = PROJECT_ROOT / ".local" / "settings.json"
SAVE_PATH = PROJECT_ROOT / ".local" / "save.json"
ACHIEVEMENTS_PATH = PROJECT_ROOT / ".local" / "achievements.json"
