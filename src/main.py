from __future__ import annotations

import flet as ft

from auth import AuthManager
from auth_service import GitHubOAuthService
from config import load_config
from todo import TodoApp
from user_store import AppUser, UserStore


APP_CONFIG = load_config()


def main(page: ft.Page):
    page.title = "ToDo App"
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.scroll = ft.ScrollMode.ADAPTIVE
    page.padding = 24

    user_store = UserStore(page.client_storage)
    auth_service = GitHubOAuthService(page, APP_CONFIG, user_store)

    def logout(_):
        auth_service.logout()
        render_login_view("You have been logged out.", ft.Colors.BLUE_700)

    def render_todo_app(user: AppUser):
        page.clean()
        todo_app = TodoApp(page, storage_namespace=f"github:{user.id}")
        page.add(
            ft.Column(
                spacing=20,
                width=720,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Column(
                                spacing=4,
                                controls=[
                                    ft.Text(f"Signed in as {user.display_name}", weight=ft.FontWeight.BOLD),
                                    ft.Text(user.username),
                                ],
                            ),
                            ft.OutlinedButton("Logout", icon=ft.Icons.LOGOUT, on_click=logout),
                        ],
                    ),
                    todo_app,
                ],
            )
        )
        page.update()
        todo_app.new_task.focus()

    auth_manager = AuthManager(page, auth_service, render_todo_app)

    def render_login_view(message: str | None = None, color: str | None = None):
        page.clean()
        auth_manager.status_text.value = message or auth_manager.status_text.value
        auth_manager.status_text.color = color
        auth_manager.set_loading(False)
        page.add(
            ft.Container(
                content=auth_manager,
                width=420,
                padding=24,
                border_radius=16,
                bgcolor=ft.Colors.SURFACE_VARIANT,
            )
        )
        page.update()

    def on_login(event: ft.LoginEvent):
        auth_manager.handle_login_event(event)

    page.on_login = on_login

    current_user = user_store.get_current_user()
    if current_user:
        render_todo_app(current_user)
    else:
        render_login_view()


ft.app(
    main,
    port=APP_CONFIG.port,
    view=ft.AppView.WEB_BROWSER,
    host=APP_CONFIG.host,
    assets_dir="assets",
)
