import sys
from enum import StrEnum
from typing import final
lazy from types import ModuleType


class Achievement(StrEnum):
    START = "START"
    FIRST_BLOOD = "FIRST_BLOOD"
    FLAWLESS = "FLAWLESS"
    DEATH = "DEATH"
    GOLD = "GOLD"
    SLASH = "SLASH"
    EXPLORER = "EXPLORER"
    LUCKY = "LUCKY"


def load_steamworks() -> ModuleType | None:
    try:
        import steamworks  # ruff: ignore[import-outside-top-level]
    except ImportError:
        return None
    return steamworks


def init_steamworks(module: ModuleType) -> bool:
    try:
        result, error = module.SteamAPI_InitEx()
        ok = module.ESteamAPIInitResult.k_ESteamAPIInitResult_OK
    except Exception as exc:  # ruff: ignore[catch-exception-or-base-exception]
        _ = sys.stderr.write(f"Steam: {exc}\n")
        return False
    if result != ok:
        _ = sys.stderr.write(f"Steam: {error}\n")
        return False
    return True


def store_achievement(module: ModuleType, name: str) -> None:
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
        self.module: ModuleType | None = module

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
        try:
            store_achievement(self.module, achievement.value)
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
