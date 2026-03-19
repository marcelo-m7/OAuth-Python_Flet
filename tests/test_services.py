from pathlib import Path

import pytest

from config import AppConfig
from repositories import Database, TaskRepository, UserRepository
from services import AuthService, TaskService
from utils import ValidationError, hash_password, verify_password


@pytest.fixture()
def config(tmp_path: Path):
    return AppConfig(
        app_name="Test App",
        app_env="test",
        app_host="127.0.0.1",
        app_port=8550,
        db_backend="sqlite",
        db_host="",
        db_port=0,
        db_name="",
        db_user="",
        db_password="",
        sqlite_path=str(tmp_path / "todo.db"),
        password_min_length=8,
        brand_name="Monynha",
        brand_signature="Marcelo Santos / Monynha Softwares",
    )


@pytest.fixture()
def services(config: AppConfig):
    database = Database(config)
    database.initialize()
    users = UserRepository(database)
    tasks = TaskRepository(database)
    return AuthService(users, config), TaskService(tasks)


def test_hash_password_is_not_plain_text():
    raw_password = "12345678"
    password_hash = hash_password(raw_password)

    assert password_hash != raw_password
    assert verify_password(raw_password, password_hash)


def test_register_and_login_flow(services):
    auth_service, _ = services

    user = auth_service.register("test@example.com", "12345678", "Monynha")
    session = auth_service.login("test@example.com", "12345678")

    assert user.email == session.email
    assert session.display_name == "Monynha"


def test_register_rejects_short_password(services):
    auth_service, _ = services

    with pytest.raises(ValidationError):
        auth_service.register("test@example.com", "123", "Monynha")


def test_task_crud_flow(services):
    auth_service, task_service = services
    user = auth_service.register("tasks@example.com", "12345678", "Tasks")

    created = task_service.create_task(user.id, "Primeira tarefa")
    updated = task_service.update_task(user.id, created.id, "Primeira tarefa atualizada", True)
    items = task_service.list_tasks(user.id)
    task_service.clear_completed(user.id)
    remaining = task_service.list_tasks(user.id)

    assert updated.completed is True
    assert items[0].title == "Primeira tarefa atualizada"
    assert remaining == []
