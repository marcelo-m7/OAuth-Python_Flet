from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


USER_INDEX_KEY = "auth.github.users"
CURRENT_USER_KEY = "auth.current_user"


@dataclass
class AppUser:
    id: str
    provider: str
    username: str
    display_name: str
    email: str | None = None
    avatar_url: str | None = None

    @classmethod
    def from_github_profile(cls, profile: dict[str, Any]) -> "AppUser":
        return cls(
            id=str(profile["id"]),
            provider="github",
            username=profile.get("login") or f"github-{profile['id']}",
            display_name=profile.get("name") or profile.get("login") or "GitHub user",
            email=profile.get("email"),
            avatar_url=profile.get("avatar_url"),
        )


class UserStore:
    def __init__(self, client_storage: Any):
        self.client_storage = client_storage

    def _load_users(self) -> dict[str, dict[str, Any]]:
        return self.client_storage.get(USER_INDEX_KEY) or {}

    def _save_users(self, users: dict[str, dict[str, Any]]) -> None:
        self.client_storage.set(USER_INDEX_KEY, users)

    def get_current_user(self) -> AppUser | None:
        user_data = self.client_storage.get(CURRENT_USER_KEY)
        return AppUser(**user_data) if user_data else None

    def upsert_github_user(self, profile: dict[str, Any]) -> tuple[AppUser, bool]:
        user = AppUser.from_github_profile(profile)
        users = self._load_users()
        created = user.id not in users
        users[user.id] = asdict(user)
        self._save_users(users)
        self.client_storage.set(CURRENT_USER_KEY, asdict(user))
        return user, created

    def clear_current_user(self) -> None:
        self.client_storage.remove(CURRENT_USER_KEY)
