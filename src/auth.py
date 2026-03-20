from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import flet as ft
from flet.auth.providers import GitHubOAuthProvider

from src.config import AppConfig, ConfigError
from src.user_store import AppUser, UserStore


@dataclass
class AuthResult:
    user: Optional[AppUser] = None
    error_message: Optional[str] = None
    is_new_user: bool = False


class AuthService:
    def __init__(self, page: ft.Page, config: AppConfig):
        self.page = page
        self.config = config
        self.user_store = UserStore(page)
        self.provider = GitHubOAuthProvider(
            client_id=config.github_oauth.client_id,
            client_secret=config.github_oauth.client_secret,
            redirect_url=config.github_oauth.redirect_uri,
        )

    def begin_github_login(self) -> None:
        self.page.login(
            self.provider,
            scope=["read:user", "user:email"],
            redirect_to_page=True,
        )

    def handle_login_event(self, event: ft.LoginEvent) -> AuthResult:
        if event.error:
            return AuthResult(error_message=self._map_login_error(event.error, event.error_description))

        auth = self.page.auth
        if auth is None or auth.user is None:
            return AuthResult(error_message="GitHub authentication finished without a user profile.")

        github_user = auth.user
        user_id = str(github_user.id)
        if not user_id:
            return AuthResult(error_message="GitHub did not return a valid user id.")

        user = AppUser(
            user_id=user_id,
            login=(github_user.data.get("login") or github_user.name or "github-user").strip(),
            display_name=(github_user.name or github_user.data.get("login") or "GitHub User").strip(),
            email=(github_user.data.get("email") or "").strip(),
            avatar_url=(github_user.data.get("avatar_url") or "").strip(),
        )
        existing_user = self.user_store.get_user(user.user_id)
        self.user_store.upsert_user(user)
        return AuthResult(user=user, is_new_user=existing_user is None)

    def logout(self) -> None:
        self.user_store.clear_active_user()
        self.page.logout()

    @staticmethod
    def _map_login_error(error: str, description: str) -> str:
        text = (description or error or "").lower()
        if "access_denied" in text or "cancel" in text or "denied" in text:
            return "GitHub login was cancelled or denied. Please try again."
        if "timeout" in text or "network" in text or "temporarily_unavailable" in text:
            return "GitHub login failed due to a network issue. Please retry in a moment."
        if "state" in text or "invalid_grant" in text or "bad_verification_code" in text:
            return "GitHub rejected the callback. Please start the sign-in flow again."
        if text:
            return f"GitHub login failed: {description or error}"
        return "GitHub login failed for an unknown reason."


class AuthController(ft.Column):
    def __init__(self, page: ft.Page, config: AppConfig, on_authenticated):
        super().__init__(spacing=16, horizontal_alignment=ft.CrossAxisAlignment.CENTER)
        self.page = page
        self.on_authenticated = on_authenticated
        self.status_text = ft.Text(value="Sign in with GitHub to securely access your TODOs.", text_align=ft.TextAlign.CENTER)
        self.progress_ring = ft.ProgressRing(visible=False)
        self.error_text = ft.Text(value="", color=ft.Colors.RED_400, visible=False, text_align=ft.TextAlign.CENTER)
        self.login_button = ft.ElevatedButton("Continue with GitHub", icon=ft.Icons.LOGIN, on_click=self._start_login)
        self.auth_service: Optional[AuthService] = None
        self.config_error: Optional[str] = None

        try:
            self.auth_service = AuthService(page, config)
        except ConfigError as exc:
            self.config_error = str(exc)
            self.login_button.disabled = True
            self.error_text.value = self.config_error
            self.error_text.visible = True
            self.status_text.value = "GitHub OAuth is not configured yet."

        self.controls = [
            ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Icon(name=ft.Icons.CHECKLIST_RTL, size=64),
                        ft.Text("Todo App", theme_style=ft.TextThemeStyle.HEADLINE_MEDIUM),
                        self.status_text,
                        self.progress_ring,
                        self.error_text,
                        self.login_button,
                    ],
                    spacing=16,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                width=420,
                padding=32,
                border_radius=20,
                bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
            )
        ]

    def _set_loading(self, loading: bool, message: Optional[str] = None) -> None:
        self.progress_ring.visible = loading
        self.login_button.disabled = loading or self.auth_service is None
        if message is not None:
            self.status_text.value = message
        self.update()

    def _start_login(self, _):
        if self.auth_service is None:
            return
        self.error_text.visible = False
        self._set_loading(True, "Redirecting to GitHub…")
        try:
            self.auth_service.begin_github_login()
        except Exception:
            self._set_loading(False, "Unable to start GitHub login.")
            self.error_text.value = "Could not open GitHub login. Please verify your OAuth configuration and try again."
            self.error_text.visible = True
            self.update()

    def handle_login(self, event: ft.LoginEvent) -> None:
        if self.auth_service is None:
            return
        self._set_loading(True, "Finalizing GitHub sign-in…")
        result = self.auth_service.handle_login_event(event)
        if result.error_message:
            self._set_loading(False, "GitHub sign-in failed.")
            self.error_text.value = result.error_message
            self.error_text.visible = True
            self.update()
            return
        user = result.user
        message = f"Welcome, {user.display_name}!" if user else "Signed in successfully."
        self._set_loading(False, message)
        self.on_authenticated(user)
