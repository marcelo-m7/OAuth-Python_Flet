from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass(slots=True)
class User:
    id: int
    email: str
    password_hash: str
    display_name: str
    created_at: Optional[datetime] = None


@dataclass(slots=True)
class TaskItem:
    id: int
    user_id: int
    title: str
    completed: bool
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
