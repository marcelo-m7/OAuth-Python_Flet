from __future__ import annotations

import flet as ft

from auth_service import AuthResult, GitHubOAuthService
from config import ConfigError


class AuthManager(ft.Column):
    def __init__(self, page: ft.Page, auth_service: GitHubOAuthService, on_authenticated):
        super().__init__(spacing=16, horizontal_alignment=ft.CrossAxisAlignment.CENTER)
        self.page = page
        self.auth_service = auth_service
        self.on_authenticated = on_authenticated
        self.progress_ring = ft.ProgressRing(visible=False, width=20, height=20)
        self.status_text = ft.Text(value="Sign in with GitHub to access your TODO list.")
        self.login_button = ft.ElevatedButton(
            text="Login with GitHub",
            icon=ft.Icons.LOGIN,
            on_click=self.login_button_click,
            disabled=not self.auth_service.is_configured(),
        )
        self.controls = [
            ft.Text("ToDo App", theme_style=ft.TextThemeStyle.HEADLINE_MEDIUM),
            self.status_text,
            self.progress_ring,
            self.login_button,
        ]
        self._update_configuration_message()

    def _update_configuration_message(self) -> None:
        if not self.auth_service.is_configured():
            self.status_text.value = (
                "GitHub OAuth is not configured. Add GITHUB_CLIENT_ID, "
                "GITHUB_CLIENT_SECRET, and GITHUB_REDIRECT_URI to your .env file."
            )
            self.status_text.color = ft.Colors.RED_700
        else:
            self.status_text.color = None

    def set_loading(self, loading: bool, message: str | None = None) -> None:
        self.progress_ring.visible = loading
        self.login_button.disabled = loading or not self.auth_service.is_configured()
        if message:
            self.status_text.value = message
        self.update()

    def login_button_click(self, e) -> None:
        try:
            self.set_loading(True, "Opening GitHub sign-in...")
            result = self.auth_service.start_login()
            self.status_text.value = result.message
        except ConfigError as exc:
            self.status_text.value = str(exc)
            self.status_text.color = ft.Colors.RED_700
            self.set_loading(False)
        except Exception:
            self.status_text.value = "Unable to start GitHub login right now. Please try again."
            self.status_text.color = ft.Colors.RED_700
            self.set_loading(False)
        finally:
            self.update()

    def handle_login_event(self, event: ft.LoginEvent) -> None:
        self.set_loading(False)
        result = self.auth_service.complete_login(event)
        self._apply_result(result)

    def _apply_result(self, result: AuthResult) -> None:
        self.status_text.value = result.message
        self.status_text.color = ft.Colors.GREEN_700 if result.success else ft.Colors.RED_700
        self.update()
        if result.success and result.user is not None:
            self.on_authenticated(result.user)
