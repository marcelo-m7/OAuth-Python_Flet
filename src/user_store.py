from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Optional

USERS_STORAGE_KEY = "users"
ACTIVE_USER_STORAGE_KEY = "active_user"


@dataclass
class AppUser:
    user_id: str
    login: str
    display_name: str
    email: str
    avatar_url: str

    @property
    def task_storage_key(self) -> str:
        return f"tasks::{self.user_id}"


class UserStore:
    def __init__(self, page):
        self.page = page

    def upsert_user(self, user: AppUser) -> AppUser:
        users = self.page.client_storage.get(USERS_STORAGE_KEY) or {}
        users[user.user_id] = asdict(user)
        self.page.client_storage.set(USERS_STORAGE_KEY, users)
        self.page.client_storage.set(ACTIVE_USER_STORAGE_KEY, user.user_id)
        return user

    def get_user(self, user_id: str) -> Optional[AppUser]:
        users = self.page.client_storage.get(USERS_STORAGE_KEY) or {}
        user_data = users.get(user_id)
        return AppUser(**user_data) if user_data else None

    def get_active_user(self) -> Optional[AppUser]:
        user_id = self.page.client_storage.get(ACTIVE_USER_STORAGE_KEY)
        if not user_id:
            return None
        return self.get_user(user_id)

    def clear_active_user(self) -> None:
        self.page.client_storage.remove(ACTIVE_USER_STORAGE_KEY)
