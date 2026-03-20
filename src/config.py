from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from cryptography.fernet import Fernet
from dotenv import load_dotenv


REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_ENV_FILES = (REPO_ROOT / ".env", REPO_ROOT / "src" / ".env")


class ConfigError(RuntimeError):
    """Raised when the application configuration is invalid."""


@dataclass(frozen=True)
class GitHubOAuthConfig:
    client_id: str
    client_secret: str
    redirect_uri: str


@dataclass(frozen=True)
class AppConfig:
    github_oauth: GitHubOAuthConfig
    fernet_key: str
    host: str
    port: int


def load_env_file(env_files: Iterable[Path] = DEFAULT_ENV_FILES) -> None:
    """Load environment variables from the first existing .env files."""

    for env_file in env_files:
        if Path(env_file).exists():
            load_dotenv(env_file, override=False)


def get_env_variable(key: str, default=None):
    return os.getenv(key, default)


def build_base_url() -> str:
    app_base_url = os.getenv("APP_BASE_URL")
    if app_base_url:
        return app_base_url.rstrip("/")

    host = os.getenv("HOST", "localhost")
    scheme = os.getenv("APP_SCHEME")
    if not scheme:
        scheme = "http" if host in ("localhost", "127.0.0.1", "0.0.0.0") else "https"

    public_port = os.getenv("PUBLIC_PORT")
    if host in ("localhost", "127.0.0.1", "0.0.0.0"):
        public_port = public_port or os.getenv("PORT", "8080")

    if public_port and not ((scheme == "http" and public_port == "80") or (scheme == "https" and public_port == "443")):
        return f"{scheme}://{host}:{public_port}"
    return f"{scheme}://{host}"


def get_github_oauth_config() -> GitHubOAuthConfig:
    client_id = os.getenv("GITHUB_CLIENT_ID", "").strip()
    client_secret = os.getenv("GITHUB_CLIENT_SECRET", "").strip()
    redirect_uri = os.getenv("GITHUB_REDIRECT_URI", "").strip() or f"{build_base_url()}/oauth_callback"

    missing = [
        name
        for name, value in (
            ("GITHUB_CLIENT_ID", client_id),
            ("GITHUB_CLIENT_SECRET", client_secret),
            ("GITHUB_REDIRECT_URI", redirect_uri),
        )
        if not value
    ]
    if missing:
        raise ConfigError(f"Missing required GitHub OAuth environment variables: {', '.join(missing)}")

    if not redirect_uri.startswith(("http://", "https://")):
        raise ConfigError("GITHUB_REDIRECT_URI must start with http:// or https://")

    return GitHubOAuthConfig(
        client_id=client_id,
        client_secret=client_secret,
        redirect_uri=redirect_uri.rstrip("/"),
    )


def get_fernet_key() -> str:
    key = os.getenv("FERNET_KEY", "").strip()
    if not key:
        key = Fernet.generate_key().decode()
        os.environ["FERNET_KEY"] = key
    return key


def get_runtime_config() -> AppConfig:
    return AppConfig(
        github_oauth=get_github_oauth_config(),
        fernet_key=get_fernet_key(),
        host=os.getenv("BIND_HOST", os.getenv("SERVER_HOST", "0.0.0.0")),
        port=int(os.getenv("PORT", "8080")),
    )
