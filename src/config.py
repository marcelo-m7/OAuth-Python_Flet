from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


ROOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_ENV_PATHS = (ROOT_DIR / ".env", ROOT_DIR / "src" / ".env")


def load_env_file() -> None:
    """Load environment variables from the first .env file found."""

    for env_path in DEFAULT_ENV_PATHS:
        if env_path.exists():
            load_dotenv(env_path, override=False)
            break


class ConfigError(ValueError):
    """Raised when required application configuration is missing or invalid."""


@dataclass(frozen=True)
class GitHubOAuthConfig:
    client_id: str
    client_secret: str
    redirect_uri: str


@dataclass(frozen=True)
class AppConfig:
    host: str
    port: int
    app_base_url: str
    github_oauth: GitHubOAuthConfig | None



def get_env_variable(key: str, default: str | None = None) -> str | None:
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

    if public_port and not (
        (scheme == "http" and public_port == "80")
        or (scheme == "https" and public_port == "443")
    ):
        return f"{scheme}://{host}:{public_port}"

    return f"{scheme}://{host}"



def _build_github_oauth_config() -> GitHubOAuthConfig | None:
    client_id = os.getenv("GITHUB_CLIENT_ID")
    client_secret = os.getenv("GITHUB_CLIENT_SECRET")
    redirect_uri = os.getenv("GITHUB_REDIRECT_URI", f"{build_base_url()}/oauth_callback")

    if not client_id and not client_secret and "GITHUB_REDIRECT_URI" not in os.environ:
        return None

    missing = []
    if not client_id:
        missing.append("GITHUB_CLIENT_ID")
    if not client_secret:
        missing.append("GITHUB_CLIENT_SECRET")
    if not redirect_uri:
        missing.append("GITHUB_REDIRECT_URI")

    if missing:
        raise ConfigError(
            "Missing GitHub OAuth environment variables: " + ", ".join(missing)
        )

    return GitHubOAuthConfig(
        client_id=client_id,
        client_secret=client_secret,
        redirect_uri=redirect_uri.rstrip("/"),
    )



def load_config() -> AppConfig:
    load_env_file()

    return AppConfig(
        host=os.getenv("BIND_HOST", os.getenv("SERVER_HOST", "0.0.0.0")),
        port=int(os.getenv("PORT", "8080")),
        app_base_url=build_base_url(),
        github_oauth=_build_github_oauth_config(),
    )
