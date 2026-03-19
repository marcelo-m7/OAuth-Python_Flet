from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator, Optional

from config import AppConfig
from models import TaskItem, User

try:
    import mysql.connector
except Exception:  # pragma: no cover
    mysql = None


class Database:
    def __init__(self, config: AppConfig):
        self.config = config
        if config.db_backend == "sqlite":
            db_path = Path(config.sqlite_path)
            db_path.parent.mkdir(parents=True, exist_ok=True)

    @contextmanager
    def connect(self) -> Iterator[object]:
        if self.config.db_backend == "sqlite":
            conn = sqlite3.connect(self.config.sqlite_path)
            conn.row_factory = sqlite3.Row
        else:
            conn = mysql.connector.connect(
                host=self.config.db_host,
                port=self.config.db_port,
                database=self.config.db_name,
                user=self.config.db_user,
                password=self.config.db_password,
                autocommit=False,
            )
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def initialize(self) -> None:
        users_sql = {
            "sqlite": """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    email TEXT NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL,
                    display_name TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """,
            "mysql": """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTO_INCREMENT,
                    email VARCHAR(255) NOT NULL UNIQUE,
                    password_hash VARCHAR(255) NOT NULL,
                    display_name VARCHAR(255) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """,
        }
        tasks_sql = {
            "sqlite": """
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    title TEXT NOT NULL,
                    completed INTEGER NOT NULL DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
                );
            """,
            "mysql": """
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTO_INCREMENT,
                    user_id INTEGER NOT NULL,
                    title VARCHAR(255) NOT NULL,
                    completed BOOLEAN NOT NULL DEFAULT FALSE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    CONSTRAINT fk_tasks_users FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                );
            """,
        }
        with self.connect() as conn:
            cursor = conn.cursor()
            cursor.execute(users_sql[self.config.db_backend])
            cursor.execute(tasks_sql[self.config.db_backend])
            cursor.close()


def _row_get(row, key: str):
    if isinstance(row, sqlite3.Row):
        return row[key]
    return row[key] if isinstance(row, dict) else getattr(row, key, None)


class UserRepository:
    def __init__(self, database: Database):
        self.database = database

    def create(self, email: str, password_hash: str, display_name: str) -> User:
        with self.database.connect() as conn:
            cursor = conn.cursor(dictionary=True) if self.database.config.db_backend == "mysql" else conn.cursor()
            cursor.execute(
                "INSERT INTO users (email, password_hash, display_name) VALUES (%s, %s, %s)" if self.database.config.db_backend == "mysql" else
                "INSERT INTO users (email, password_hash, display_name) VALUES (?, ?, ?)",
                (email, password_hash, display_name),
            )
            user_id = cursor.lastrowid
            cursor.close()
        return self.get_by_id(user_id)

    def get_by_email(self, email: str) -> Optional[User]:
        with self.database.connect() as conn:
            cursor = conn.cursor(dictionary=True) if self.database.config.db_backend == "mysql" else conn.cursor()
            cursor.execute(
                "SELECT id, email, password_hash, display_name, created_at FROM users WHERE email = %s" if self.database.config.db_backend == "mysql" else
                "SELECT id, email, password_hash, display_name, created_at FROM users WHERE email = ?",
                (email,),
            )
            row = cursor.fetchone()
            cursor.close()
        return self._map_user(row) if row else None

    def get_by_id(self, user_id: int) -> Optional[User]:
        with self.database.connect() as conn:
            cursor = conn.cursor(dictionary=True) if self.database.config.db_backend == "mysql" else conn.cursor()
            cursor.execute(
                "SELECT id, email, password_hash, display_name, created_at FROM users WHERE id = %s" if self.database.config.db_backend == "mysql" else
                "SELECT id, email, password_hash, display_name, created_at FROM users WHERE id = ?",
                (user_id,),
            )
            row = cursor.fetchone()
            cursor.close()
        return self._map_user(row) if row else None

    @staticmethod
    def _map_user(row) -> User:
        return User(
            id=_row_get(row, "id"),
            email=_row_get(row, "email"),
            password_hash=_row_get(row, "password_hash"),
            display_name=_row_get(row, "display_name"),
            created_at=_row_get(row, "created_at"),
        )


class TaskRepository:
    def __init__(self, database: Database):
        self.database = database

    def list_by_user(self, user_id: int) -> list[TaskItem]:
        with self.database.connect() as conn:
            cursor = conn.cursor(dictionary=True) if self.database.config.db_backend == "mysql" else conn.cursor()
            cursor.execute(
                "SELECT id, user_id, title, completed, created_at, updated_at FROM tasks WHERE user_id = %s ORDER BY created_at DESC, id DESC" if self.database.config.db_backend == "mysql" else
                "SELECT id, user_id, title, completed, created_at, updated_at FROM tasks WHERE user_id = ? ORDER BY created_at DESC, id DESC",
                (user_id,),
            )
            rows = cursor.fetchall()
            cursor.close()
        return [self._map_task(row) for row in rows]

    def create(self, user_id: int, title: str) -> TaskItem:
        with self.database.connect() as conn:
            cursor = conn.cursor(dictionary=True) if self.database.config.db_backend == "mysql" else conn.cursor()
            cursor.execute(
                "INSERT INTO tasks (user_id, title, completed) VALUES (%s, %s, %s)" if self.database.config.db_backend == "mysql" else
                "INSERT INTO tasks (user_id, title, completed) VALUES (?, ?, ?)",
                (user_id, title, False),
            )
            task_id = cursor.lastrowid
            cursor.close()
        return self.get(task_id, user_id)

    def get(self, task_id: int, user_id: int) -> Optional[TaskItem]:
        with self.database.connect() as conn:
            cursor = conn.cursor(dictionary=True) if self.database.config.db_backend == "mysql" else conn.cursor()
            cursor.execute(
                "SELECT id, user_id, title, completed, created_at, updated_at FROM tasks WHERE id = %s AND user_id = %s" if self.database.config.db_backend == "mysql" else
                "SELECT id, user_id, title, completed, created_at, updated_at FROM tasks WHERE id = ? AND user_id = ?",
                (task_id, user_id),
            )
            row = cursor.fetchone()
            cursor.close()
        return self._map_task(row) if row else None

    def update(self, task_id: int, user_id: int, title: str, completed: bool) -> Optional[TaskItem]:
        with self.database.connect() as conn:
            cursor = conn.cursor(dictionary=True) if self.database.config.db_backend == "mysql" else conn.cursor()
            cursor.execute(
                "UPDATE tasks SET title = %s, completed = %s WHERE id = %s AND user_id = %s" if self.database.config.db_backend == "mysql" else
                "UPDATE tasks SET title = ?, completed = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ? AND user_id = ?",
                (title, completed, task_id, user_id),
            )
            cursor.close()
        return self.get(task_id, user_id)

    def delete(self, task_id: int, user_id: int) -> None:
        with self.database.connect() as conn:
            cursor = conn.cursor(dictionary=True) if self.database.config.db_backend == "mysql" else conn.cursor()
            cursor.execute(
                "DELETE FROM tasks WHERE id = %s AND user_id = %s" if self.database.config.db_backend == "mysql" else
                "DELETE FROM tasks WHERE id = ? AND user_id = ?",
                (task_id, user_id),
            )
            cursor.close()

    def delete_completed(self, user_id: int) -> None:
        with self.database.connect() as conn:
            cursor = conn.cursor(dictionary=True) if self.database.config.db_backend == "mysql" else conn.cursor()
            cursor.execute(
                "DELETE FROM tasks WHERE user_id = %s AND completed = %s" if self.database.config.db_backend == "mysql" else
                "DELETE FROM tasks WHERE user_id = ? AND completed = ?",
                (user_id, True),
            )
            cursor.close()

    @staticmethod
    def _map_task(row) -> TaskItem:
        return TaskItem(
            id=_row_get(row, "id"),
            user_id=_row_get(row, "user_id"),
            title=_row_get(row, "title"),
            completed=bool(_row_get(row, "completed")),
            created_at=_row_get(row, "created_at"),
            updated_at=_row_get(row, "updated_at"),
        )
