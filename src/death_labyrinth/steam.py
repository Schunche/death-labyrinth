import os
import sys
from enum import StrEnum
from importlib import import_module
from typing import Protocol, cast, final

INIT_OK = 0
APP_ID = 480
APP_ID_KEY = "SteamAppId"
STEAMWORKS = "steamworks"


class Achievement(StrEnum):
    START = "START"
    FIRST_BLOOD = "FIRST_BLOOD"
    FLAWLESS = "FLAWLESS"
    DEATH = "DEATH"
    GOLD = "GOLD"
    SLASH = "SLASH"
    EXPLORER = "EXPLORER"
    LUCKY = "LUCKY"


ACHIEVEMENT_NAMES: dict[Achievement, str] = {
    Achievement.START: "FIRST STEPS",
    Achievement.FIRST_BLOOD: "FIRST BLOOD",
    Achievement.FLAWLESS: "FLAWLESS",
    Achievement.DEATH: "MEMENTO MORI",
    Achievement.GOLD: "GOLD DIGGER",
    Achievement.SLASH: "SPORE SLICER",
    Achievement.EXPLORER: "EXPLORER",
    Achievement.LUCKY: "BORN LUCKY",
}
TEST_APP_ID = "480"
TEST_NAMES: dict[Achievement, str] = {
    Achievement.START: "ACH_WIN_ONE_GAME",
    Achievement.FIRST_BLOOD: "ACH_WIN_100_GAMES",
    Achievement.GOLD: "ACH_TRAVEL_FAR_SINGLE",
    Achievement.EXPLORER: "ACH_TRAVEL_FAR_ACCUM",
}


def api_name(achievement: Achievement) -> str | None:
    if os.environ.get(APP_ID_KEY) == TEST_APP_ID:
        return TEST_NAMES.get(achievement)
    return achievement.value


class UserStats(Protocol):
    def GetAchievement(self, name: str, /) -> tuple[bool, bool]: ...  # ruff: ignore[non-lowercase-function-name]

    def SetAchievement(self, name: str, /) -> bool: ...  # ruff: ignore[non-lowercase-function-name]

    def StoreStats(self) -> bool: ...  # ruff: ignore[non-lowercase-function-name]

    def ResetAllStats(self, achievements: bool, /) -> bool: ...  # ruff: ignore[non-lowercase-function-name, boolean-annotated-positional-parameter]


class Steamworks(Protocol):
    def SteamAPI_InitEx(self) -> tuple[int, str]: ...  # ruff: ignore[non-lowercase-function-name]

    def SteamAPI_RunCallbacks(self) -> None: ...  # ruff: ignore[non-lowercase-function-name]

    def SteamAPI_Shutdown(self) -> None: ...  # ruff: ignore[non-lowercase-function-name]

    def SteamUserStats(self) -> UserStats | None: ...  # ruff: ignore[non-lowercase-function-name]


def as_steamworks(module: object) -> Steamworks:
    return cast("Steamworks", module)


def load_steamworks() -> Steamworks | None:
    try:
        return as_steamworks(import_module(STEAMWORKS))
    except ImportError:
        return None


def init_steamworks(module: Steamworks) -> bool:
    if os.environ.get(APP_ID_KEY, "0") == "0":
        os.environ[APP_ID_KEY] = str(APP_ID)
    try:
        result, error = module.SteamAPI_InitEx()
    except Exception as exc:  # ruff: ignore[catch-exception-or-base-exception]
        print(f"Steam: {exc}", file=sys.stderr)  # ruff: ignore[print]
        return False
    if int(result) != INIT_OK:
        print(f"Steam: {error}", file=sys.stderr)  # ruff: ignore[print]
        return False
    return True


def store_achievement(module: Steamworks, name: str) -> None:
    stats = module.SteamUserStats()
    if stats is None:
        return
    ok, achieved = stats.GetAchievement(name)
    if ok and achieved:
        return
    _ = stats.SetAchievement(name)
    _ = stats.StoreStats()


@final
class Steam:
    def __init__(self) -> None:
        self.unlocked: set[Achievement] = set()
        module = load_steamworks()
        if module is not None and not init_steamworks(module):
            module = None
        self.module: Steamworks | None = module

    @property
    def active(self) -> bool:
        return self.module is not None

    def update(self) -> None:
        if self.module is None:
            return
        try:
            self.module.SteamAPI_RunCallbacks()
        except Exception:  # ruff: ignore[catch-exception-or-base-exception]
            return

    def unlock(self, achievement: Achievement) -> None:
        if self.module is None or achievement in self.unlocked:
            return
        self.unlocked.add(achievement)
        name = api_name(achievement)
        if name is None:
            return
        try:
            store_achievement(self.module, name)
        except Exception:  # ruff: ignore[catch-exception-or-base-exception]
            return

    def release(self) -> None:
        if self.module is None:
            return
        module = self.module
        self.module = None
        try:
            module.SteamAPI_Shutdown()
        except Exception:  # ruff: ignore[catch-exception-or-base-exception]
            return

    def reset(self) -> None:
        self.unlocked.clear()
        if self.module is None:
            return
        try:
            stats = self.module.SteamUserStats()
            if stats is not None:
                _ = stats.ResetAllStats(True)  # ruff: ignore[boolean-positional-value-in-call]
                _ = stats.StoreStats()
        except Exception:  # ruff: ignore[catch-exception-or-base-exception]
            return
