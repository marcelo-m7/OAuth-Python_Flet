from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_ENV_FILES = [BASE_DIR / ".env", BASE_DIR / "src" / ".env"]


class ConfigError(RuntimeError):
    pass


@dataclass(slots=True)
class AppConfig:
    app_name: str
    app_env: str
    app_host: str
    app_port: int
    db_backend: str
    db_host: str
    db_port: int
    db_name: str
    db_user: str
    db_password: str
    sqlite_path: str
    password_min_length: int
    brand_name: str
    brand_signature: str


def load_env() -> None:
    for env_file in DEFAULT_ENV_FILES:
        if env_file.exists():
            load_dotenv(env_file, override=False)


def _get_int(name: str, default: int) -> int:
    value = os.getenv(name)
    if value is None or value == "":
        return default
    try:
        return int(value)
    except ValueError as exc:
        raise ConfigError(f"Variável {name} deve ser numérica.") from exc


def get_config() -> AppConfig:
    load_env()
    backend = os.getenv("DB_BACKEND", "sqlite").strip().lower()
    if backend not in {"sqlite", "mysql"}:
        raise ConfigError("DB_BACKEND deve ser 'sqlite' ou 'mysql'.")

    config = AppConfig(
        app_name=os.getenv("APP_NAME", "Monynha TODO App"),
        app_env=os.getenv("APP_ENV", "development"),
        app_host=os.getenv("APP_HOST", "0.0.0.0"),
        app_port=_get_int("APP_PORT", 8080),
        db_backend=backend,
        db_host=os.getenv("DB_HOST", "localhost"),
        db_port=_get_int("DB_PORT", 3306),
        db_name=os.getenv("DB_NAME", "monynha_todo"),
        db_user=os.getenv("DB_USER", ""),
        db_password=os.getenv("DB_PASSWORD", ""),
        sqlite_path=os.getenv("SQLITE_PATH", str(BASE_DIR / "data" / "todo.db")),
        password_min_length=_get_int("PASSWORD_MIN_LENGTH", 8),
        brand_name=os.getenv("BRAND_NAME", "Monynha Softwares"),
        brand_signature=os.getenv("BRAND_SIGNATURE", "Marcelo Santos / Monynha Softwares"),
    )

    if config.db_backend == "mysql":
        missing = [
            name for name, value in {
                "DB_HOST": config.db_host,
                "DB_NAME": config.db_name,
                "DB_USER": config.db_user,
                "DB_PASSWORD": config.db_password,
            }.items() if not value
        ]
        if missing:
            raise ConfigError(
                "Configuração MySQL incompleta. Defina: " + ", ".join(missing)
            )

    return config
