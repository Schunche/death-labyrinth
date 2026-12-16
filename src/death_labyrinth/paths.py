from pathlib import Path

ASSETS = Path(__file__).resolve().parents[2] / "assets"
IMAGE_DIR = ASSETS / "media" / "images"
FONT_DIR = ASSETS / "fonts"
FONT_PATH = FONT_DIR / "Special_Elite" / "SpecialElite-Regular.ttf"
PIXEL_FONT_PATH = FONT_DIR / "PxPlus_ToshibaTxL1" / "PxPlus_ToshibaTxL1_8x16.ttf"
MENU_IMAGE = IMAGE_DIR / "menu.png"
STORY_PATH = ASSETS / "story.json"
