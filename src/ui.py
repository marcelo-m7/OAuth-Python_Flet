from __future__ import annotations

import flet as ft

from config import AppConfig
from models import TaskItem
from services import AuthService, SessionUser, TaskService
from utils import ValidationError

MONYNHA_PRIMARY = "#5B3DF5"
MONYNHA_SECONDARY = "#00BFA6"
MONYNHA_BG = "#F5F7FF"
MONYNHA_SURFACE = "#FFFFFF"
MONYNHA_TEXT = "#1D2440"
MONYNHA_MUTED = "#69708C"
MONYNHA_DANGER = "#E05353"


class TaskRow(ft.Card):
    def __init__(self, task: TaskItem, on_toggle, on_edit, on_delete):
        super().__init__(elevation=1, color=MONYNHA_SURFACE)
        self.task = task
        self.on_toggle = on_toggle
        self.on_edit = on_edit
        self.on_delete = on_delete
        self.title_field = ft.TextField(value=task.title, dense=True, border_radius=10)
        self.editing = False
        self.content = self._build_content()

    def _build_content(self):
        title_control = self.title_field if self.editing else ft.Text(
            self.task.title,
            color=MONYNHA_TEXT,
            weight=ft.FontWeight.W_500,
            expand=True,
        )
        save_or_edit = ft.IconButton(
            icon=ft.Icons.SAVE_OUTLINED if self.editing else ft.Icons.EDIT_OUTLINED,
            icon_color=MONYNHA_PRIMARY,
            tooltip="Guardar" if self.editing else "Editar",
            on_click=self._handle_edit,
        )
        return ft.Container(
            padding=ft.padding.symmetric(horizontal=10, vertical=8),
            content=ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Checkbox(value=self.task.completed, on_change=self._handle_toggle),
                    title_control,
                    save_or_edit,
                    ft.IconButton(
                        icon=ft.Icons.DELETE_OUTLINE,
                        icon_color=MONYNHA_DANGER,
                        tooltip="Excluir",
                        on_click=lambda e: self.on_delete(self.task.id),
                    ),
                ],
            ),
        )

    def _handle_toggle(self, e):
        self.on_toggle(self.task.id, self.task.title, bool(e.control.value))

    def _handle_edit(self, e):
        if self.editing:
            self.on_edit(self.task.id, self.title_field.value, self.task.completed)
        self.editing = not self.editing
        self.content = self._build_content()
        self.update()


class MonynhaTodoApp:
    def __init__(self, page: ft.Page, auth_service: AuthService, task_service: TaskService, config: AppConfig):
        self.page = page
        self.auth_service = auth_service
        self.task_service = task_service
        self.config = config
        self.session_user: SessionUser | None = None
        self.mode = ft.Tabs(selected_index=0, tabs=[ft.Tab(text="Entrar"), ft.Tab(text="Criar conta")], on_change=lambda e: self.render())
        self.feedback = ft.Text(color=MONYNHA_DANGER)
        self.email = ft.TextField(label="E-mail", prefix_icon=ft.Icons.MAIL_OUTLINE, border_radius=12)
        self.password = ft.TextField(label="Password", password=True, can_reveal_password=True, prefix_icon=ft.Icons.LOCK_OUTLINE, border_radius=12)
        self.display_name = ft.TextField(label="Nome", prefix_icon=ft.Icons.PERSON_OUTLINE, border_radius=12)
        self.new_task = ft.TextField(label="Nova tarefa", hint_text="Defina a próxima prioridade", expand=True, border_radius=12, on_submit=self.handle_add_task)
        self.task_column = ft.Column(spacing=10)
        self.filter_value = "all"
        self.page.theme_mode = ft.ThemeMode.LIGHT
        self.page.bgcolor = MONYNHA_BG
        self.page.title = self.config.app_name
        self.page.padding = 24
        self.page.scroll = ft.ScrollMode.ADAPTIVE

    def notify(self, message: str, error: bool = False):
        self.feedback.value = message
        self.feedback.color = MONYNHA_DANGER if error else MONYNHA_SECONDARY
        self.page.update()

    def bootstrap(self):
        self.render()

    def render(self):
        self.page.clean()
        self.page.add(self._shell())
        self.page.update()

    def _shell(self):
        content = self._dashboard() if self.session_user else self._auth_card()
        return ft.ResponsiveRow([
            ft.Container(
                col={"sm": 12, "md": 8, "lg": 6},
                margin=ft.margin.only(top=24),
                content=content,
            )
        ], alignment=ft.MainAxisAlignment.CENTER)

    def _brand_header(self):
        return ft.Column(
            spacing=6,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.CENTER,
                    controls=[ft.Icon(ft.Icons.CHECK_CIRCLE_ROUNDED, color=MONYNHA_PRIMARY, size=36), ft.Text("Monynha TODO", size=30, weight=ft.FontWeight.BOLD, color=MONYNHA_TEXT)],
                ),
                ft.Text("Organização simples, segura e pronta para crescer.", text_align=ft.TextAlign.CENTER, color=MONYNHA_MUTED),
                ft.Text(self.config.brand_signature, size=12, color=MONYNHA_MUTED, italic=True, text_align=ft.TextAlign.CENTER),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        )

    def _auth_card(self):
        is_register = self.mode.selected_index == 1
        form_controls = [self._brand_header(), self.mode]
        if is_register:
            form_controls.append(self.display_name)
        form_controls.extend([
            self.email,
            self.password,
            self.feedback,
            ft.ElevatedButton(
                text="Criar conta" if is_register else "Entrar",
                bgcolor=MONYNHA_PRIMARY,
                color=ft.Colors.WHITE,
                style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=12), padding=18),
                on_click=self.handle_submit_auth,
            ),
        ])
        return ft.Card(
            elevation=6,
            color=MONYNHA_SURFACE,
            content=ft.Container(padding=28, content=ft.Column(spacing=16, controls=form_controls)),
        )

    def _dashboard(self):
        tasks = self.task_service.list_tasks(self.session_user.id)
        visible_tasks = [task for task in tasks if self.filter_value == "all" or (self.filter_value == "active" and not task.completed) or (self.filter_value == "completed" and task.completed)]
        self.task_column.controls = [TaskRow(task, self.handle_toggle_task, self.handle_edit_task, self.handle_delete_task) for task in visible_tasks]
        active_count = sum(not task.completed for task in tasks)
        return ft.Column(
            spacing=18,
            controls=[
                self._brand_header(),
                ft.Card(
                    elevation=6,
                    color=MONYNHA_SURFACE,
                    content=ft.Container(
                        padding=24,
                        content=ft.Column(
                            spacing=16,
                            controls=[
                                ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                                    ft.Column(spacing=4, controls=[
                                        ft.Text(f"Olá, {self.session_user.display_name}", size=24, weight=ft.FontWeight.BOLD, color=MONYNHA_TEXT),
                                        ft.Text("Gerencie tarefas com segurança e foco.", color=MONYNHA_MUTED),
                                    ]),
                                    ft.OutlinedButton("Sair", on_click=self.handle_logout),
                                ]),
                                ft.Row(controls=[self.new_task, ft.FloatingActionButton(icon=ft.Icons.ADD_TASK, bgcolor=MONYNHA_SECONDARY, on_click=self.handle_add_task)]),
                                ft.Row(spacing=8, controls=[
                                    ft.ChoiceChip(label=ft.Text("Todas"), selected=self.filter_value == "all", on_select=lambda e: self.set_filter("all")),
                                    ft.ChoiceChip(label=ft.Text("Ativas"), selected=self.filter_value == "active", on_select=lambda e: self.set_filter("active")),
                                    ft.ChoiceChip(label=ft.Text("Concluídas"), selected=self.filter_value == "completed", on_select=lambda e: self.set_filter("completed")),
                                ]),
                                self.feedback,
                                self.task_column,
                                ft.Row(alignment=ft.MainAxisAlignment.SPACE_BETWEEN, controls=[
                                    ft.Text(f"{active_count} tarefa(s) ativa(s)", color=MONYNHA_MUTED),
                                    ft.TextButton("Limpar concluídas", on_click=self.handle_clear_completed),
                                ])
                            ],
                        ),
                    ),
                ),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        )

    def set_filter(self, value: str):
        self.filter_value = value
        self.render()

    def handle_submit_auth(self, e):
        try:
            if self.mode.selected_index == 1:
                user = self.auth_service.register(self.email.value, self.password.value, self.display_name.value)
                self.session_user = SessionUser(id=user.id, email=user.email, display_name=user.display_name)
                self.notify("Conta criada com sucesso.")
            else:
                self.session_user = self.auth_service.login(self.email.value, self.password.value)
                self.notify("Login realizado com sucesso.")
            self.email.value = ""
            self.password.value = ""
            self.display_name.value = ""
            self.render()
        except ValidationError as exc:
            self.notify(str(exc), error=True)

    def handle_logout(self, e):
        self.session_user = None
        self.filter_value = "all"
        self.notify("Sessão encerrada.")
        self.render()

    def handle_add_task(self, e):
        try:
            self.task_service.create_task(self.session_user.id, self.new_task.value)
            self.new_task.value = ""
            self.notify("Tarefa adicionada.")
            self.render()
        except ValidationError as exc:
            self.notify(str(exc), error=True)

    def handle_toggle_task(self, task_id: int, title: str, completed: bool):
        try:
            self.task_service.update_task(self.session_user.id, task_id, title, completed)
            self.notify("Tarefa atualizada.")
            self.render()
        except ValidationError as exc:
            self.notify(str(exc), error=True)

    def handle_edit_task(self, task_id: int, title: str, completed: bool):
        self.handle_toggle_task(task_id, title, completed)

    def handle_delete_task(self, task_id: int):
        self.task_service.delete_task(self.session_user.id, task_id)
        self.notify("Tarefa removida.")
        self.render()

    def handle_clear_completed(self, e):
        self.task_service.clear_completed(self.session_user.id)
        self.notify("Tarefas concluídas removidas.")
        self.render()
