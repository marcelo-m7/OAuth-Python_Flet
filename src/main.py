import flet as ft

from src.auth import AuthController
from src.config import get_runtime_config, load_env_file
from src.todo import TodoApp
from src.user_store import UserStore


load_env_file()
RUNTIME_CONFIG = get_runtime_config()


def main(page: ft.Page):
    page.title = "ToDo App"
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.scroll = ft.ScrollMode.ADAPTIVE
    page.theme_mode = ft.ThemeMode.SYSTEM
    user_store = UserStore(page)

    def render_login_view(message: str | None = None):
        page.clean()
        auth_controller = AuthController(page, RUNTIME_CONFIG, on_authenticated=render_todo_view)
        if message:
            auth_controller.status_text.value = message
        page.on_login = auth_controller.handle_login
        page.add(auth_controller)
        page.update()

    def render_todo_view(user):
        page.clean()
        todo_app = TodoApp(page, user=user, fernet_key=RUNTIME_CONFIG.fernet_key, on_logout=handle_logout)
        page.add(todo_app)
        page.update()
        todo_app.new_task.focus()

    def handle_logout(_):
        user_store.clear_active_user()
        page.logout()
        render_login_view("You have been signed out.")

    existing_user = user_store.get_active_user()
    if existing_user:
        render_todo_view(existing_user)
    else:
        render_login_view()


ft.app(
    main,
    port=RUNTIME_CONFIG.port,
    view=ft.AppView.WEB_BROWSER,
    host=RUNTIME_CONFIG.host,
    assets_dir="assets",
)
