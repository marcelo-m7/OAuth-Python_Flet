from __future__ import annotations

from dataclasses import dataclass

from config import AppConfig
from models import TaskItem, User
from repositories import TaskRepository, UserRepository
from utils import (
    ValidationError,
    hash_password,
    validate_email,
    validate_password_strength,
    validate_required,
    verify_password,
)


@dataclass(slots=True)
class SessionUser:
    id: int
    email: str
    display_name: str


class AuthService:
    def __init__(self, users: UserRepository, config: AppConfig):
        self.users = users
        self.config = config

    def register(self, email: str, password: str, display_name: str) -> User:
        email = validate_email(email)
        display_name = validate_required(display_name, "nome")
        validate_password_strength(password, self.config.password_min_length)
        if self.users.get_by_email(email):
            raise ValidationError("Já existe uma conta cadastrada com este e-mail.")
        password_hash = hash_password(password)
        return self.users.create(email=email, password_hash=password_hash, display_name=display_name)

    def login(self, email: str, password: str) -> SessionUser:
        email = validate_email(email)
        validate_required(password, "password")
        user = self.users.get_by_email(email)
        if not user:
            raise ValidationError("Credenciais inválidas.")

        if verify_password(password, user.password_hash):
            return SessionUser(id=user.id, email=user.email, display_name=user.display_name)

        if user.password_hash == password:
            upgraded_hash = hash_password(password)
            # fallback seguro para migração gradual de legado em texto plano
            with self.users.database.connect() as conn:
                cursor = conn.cursor(dictionary=True) if self.users.database.config.db_backend == "mysql" else conn.cursor()
                cursor.execute(
                    "UPDATE users SET password_hash = %s WHERE id = %s" if self.users.database.config.db_backend == "mysql" else
                    "UPDATE users SET password_hash = ? WHERE id = ?",
                    (upgraded_hash, user.id),
                )
                cursor.close()
            return SessionUser(id=user.id, email=user.email, display_name=user.display_name)

        raise ValidationError("Credenciais inválidas.")


class TaskService:
    def __init__(self, tasks: TaskRepository):
        self.tasks = tasks

    def list_tasks(self, user_id: int) -> list[TaskItem]:
        return self.tasks.list_by_user(user_id)

    def create_task(self, user_id: int, title: str) -> TaskItem:
        title = validate_required(title, "tarefa")
        return self.tasks.create(user_id=user_id, title=title)

    def update_task(self, user_id: int, task_id: int, title: str, completed: bool) -> TaskItem:
        title = validate_required(title, "tarefa")
        task = self.tasks.update(task_id=task_id, user_id=user_id, title=title, completed=completed)
        if not task:
            raise ValidationError("Tarefa não encontrada.")
        return task

    def delete_task(self, user_id: int, task_id: int) -> None:
        self.tasks.delete(task_id=task_id, user_id=user_id)

    def clear_completed(self, user_id: int) -> None:
        self.tasks.delete_completed(user_id=user_id)
