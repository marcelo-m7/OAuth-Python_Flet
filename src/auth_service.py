from __future__ import annotations

from dataclasses import dataclass

import flet as ft
from flet.auth.providers import GitHubOAuthProvider

from config import AppConfig, ConfigError
from user_store import AppUser, UserStore


@dataclass
class AuthResult:
    success: bool
    message: str
    user: AppUser | None = None
    created: bool = False


class GitHubOAuthService:
    def __init__(self, page: ft.Page, config: AppConfig, user_store: UserStore):
        self.page = page
        self.config = config
        self.user_store = user_store

    def is_configured(self) -> bool:
        return self.config.github_oauth is not None

    def get_provider(self) -> GitHubOAuthProvider:
        github_oauth = self.config.github_oauth
        if github_oauth is None:
            raise ConfigError(
                "GitHub OAuth is not configured. Set GITHUB_CLIENT_ID, "
                "GITHUB_CLIENT_SECRET, and GITHUB_REDIRECT_URI in your environment."
            )

        return GitHubOAuthProvider(
            client_id=github_oauth.client_id,
            client_secret=github_oauth.client_secret,
            redirect_url=github_oauth.redirect_uri,
        )

    def start_login(self) -> AuthResult:
        provider = self.get_provider()
        self.page.login(
            provider,
            fetch_user=True,
            scope=["read:user", "user:email"],
            redirect_to_page=True,
        )
        return AuthResult(success=True, message="Redirecting to GitHub for authentication...")

    def complete_login(self, event: ft.LoginEvent) -> AuthResult:
        if event.error:
            description = f": {event.error_description}" if event.error_description else ""
            return AuthResult(
                success=False,
                message=f"GitHub login failed ({event.error}){description}",
            )

        authorization = self.page.auth
        if authorization is None or authorization.user is None:
            return AuthResult(
                success=False,
                message="GitHub login did not return a user profile. Please try again.",
            )

        user, created = self.user_store.upsert_github_user(authorization.user.data)
        message = (
            f"Welcome, {user.display_name}! Your account was created successfully."
            if created
            else f"Welcome back, {user.display_name}!"
        )
        return AuthResult(success=True, message=message, user=user, created=created)

    def logout(self) -> None:
        self.user_store.clear_current_user()
        self.page.logout()
