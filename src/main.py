from __future__ import annotations

import flet as ft

from config import ConfigError, get_config
from repositories import Database, TaskRepository, UserRepository
from services import AuthService, TaskService
from ui import MonynhaTodoApp


def main(page: ft.Page):
    try:
        config = get_config()
        database = Database(config)
        database.initialize()
        auth_service = AuthService(UserRepository(database), config)
        task_service = TaskService(TaskRepository(database))
    except ConfigError as exc:
        page.add(ft.Text(f"Erro de configuração: {exc}", color=ft.Colors.RED))
        return
    except Exception as exc:  # pragma: no cover
        page.add(ft.Text(f"Falha ao iniciar a aplicação: {exc}", color=ft.Colors.RED))
        return

    app = MonynhaTodoApp(page, auth_service, task_service, config)
    app.bootstrap()


if __name__ == "__main__":
    app_config = get_config()
    ft.app(
        target=main,
        port=app_config.app_port,
        host=app_config.app_host,
        view=ft.AppView.WEB_BROWSER,
        assets_dir="assets",
    )
