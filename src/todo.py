import flet as ft
import json
from cryptography.fernet import Fernet

from src.user_store import AppUser


class Task(ft.Column):
    def __init__(self, task_name, task_status_change, task_delete):
        super().__init__()
        self.completed = False
        self.task_name = task_name
        self.task_status_change = task_status_change
        self.task_delete = task_delete
        self.display_task = ft.Checkbox(
            value=False, label=self.task_name, on_change=self.status_changed
        )
        self.edit_name = ft.TextField(expand=1)
        self.display_view = self._display_view()
        self.edit_view = self._edit_view()
        self.controls = [self.display_view, self.edit_view]

    def edit_clicked(self, e):
        self.edit_name.value = self.display_task.label
        self.display_view.visible = False
        self.edit_view.visible = True
        self.update()

    def save_clicked(self, e):
        self.display_task.label = self.edit_name.value
        self.task_name = self.edit_name.value
        self.display_view.visible = True
        self.edit_view.visible = False
        self.update()
        self.task_status_change(self)

    def status_changed(self, e):
        self.completed = self.display_task.value
        self.task_status_change(self)

    def delete_clicked(self, e):
        self.task_delete(self)

    def _display_view(self):
        return ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                self.display_task,
                ft.Row(
                    spacing=0,
                    controls=[
                        ft.IconButton(
                            icon=ft.Icons.CREATE_OUTLINED,
                            tooltip="Edit To-Do",
                            on_click=self.edit_clicked,
                        ),
                        ft.IconButton(
                            ft.Icons.DELETE_OUTLINE,
                            tooltip="Delete To-Do",
                            on_click=self.delete_clicked,
                        ),
                    ],
                ),
            ],
        )

    def _edit_view(self):
        return ft.Row(
            visible=False,
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                self.edit_name,
                ft.IconButton(
                    icon=ft.Icons.DONE_OUTLINE_OUTLINED,
                    icon_color=ft.Colors.GREEN,
                    tooltip="Update To-Do",
                    on_click=self.save_clicked,
                ),
            ],
        )


class TodoApp(ft.Column):
    def __init__(self, page, user: AppUser, fernet_key: str, on_logout):
        super().__init__()
        self.page = page
        self.user = user
        self.fernet = Fernet(fernet_key)
        self.storage_key = user.task_storage_key
        self.on_logout = on_logout
        self.new_task = ft.TextField(
            hint_text="What needs to be done?", on_submit=self.add_clicked, expand=True
        )
        self.tasks = ft.Column()
        self.filter = ft.Tabs(
            scrollable=False,
            selected_index=0,
            on_change=self.tabs_changed,
            tabs=[ft.Tab(text="all"), ft.Tab(text="active"), ft.Tab(text="completed")],
        )
        self.items_left = ft.Text("0 items left")
        self.controls = self._controls()
        self.load_tasks()

    def add_clicked(self, e):
        if self.new_task.value.strip():
            task = Task(self.new_task.value, self.task_status_change, self.task_delete)
            self.tasks.controls.append(task)
            self.new_task.value = ""
            self.new_task.focus()
            self.update()
            self.save_tasks()

    def task_status_change(self, task):
        self.update()
        self.save_tasks()

    def task_delete(self, task):
        self.tasks.controls.remove(task)
        self.update()
        self.save_tasks()

    def tabs_changed(self, e):
        self.update()

    def clear_clicked(self, e):
        for task in self.tasks.controls[:]:
            if task.completed:
                self.task_delete(task)
        self.save_tasks()

    def before_update(self):
        status = self.filter.tabs[self.filter.selected_index].text
        count = 0
        for task in self.tasks.controls:
            task.visible = (
                status == "all"
                or (status == "active" and task.completed is False)
                or (status == "completed" and task.completed)
            )
            if not task.completed:
                count += 1
        self.items_left.value = f"{count} active item(s) left"

    def save_tasks(self):
        tasks_data = [{"name": task.task_name, "completed": task.completed} for task in self.tasks.controls]
        tasks_data_json = json.dumps(tasks_data).encode()
        tasks_data_encrypted = self.fernet.encrypt(tasks_data_json)
        self.page.client_storage.set(self.storage_key, tasks_data_encrypted.decode())

    def load_tasks(self):
        tasks_data_encrypted = self.page.client_storage.get(self.storage_key)
        if tasks_data_encrypted:
            try:
                tasks_data_json = self.fernet.decrypt(tasks_data_encrypted.encode())
                tasks_data = json.loads(tasks_data_json.decode())
                for task_data in tasks_data:
                    task = Task(task_data["name"], self.task_status_change, self.task_delete)
                    task.completed = task_data["completed"]
                    task.display_task.value = task_data["completed"]
                    self.tasks.controls.append(task)
            except Exception:
                self.page.client_storage.remove(self.storage_key)

    def _controls(self):
        return [
            ft.Row(
                controls=[
                    ft.Column(
                        controls=[
                            ft.Text(value="Todos", theme_style=ft.TextThemeStyle.HEADLINE_MEDIUM),
                            ft.Text(value=f"Signed in as @{self.user.login}"),
                        ],
                        spacing=4,
                    ),
                    ft.OutlinedButton(text="Logout", icon=ft.Icons.LOGOUT, on_click=self.on_logout),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            ft.Row(
                controls=[
                    self.new_task,
                    ft.FloatingActionButton(icon=ft.Icons.ADD, on_click=self.add_clicked),
                ],
            ),
            ft.Column(
                spacing=25,
                controls=[
                    self.filter,
                    self.tasks,
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            self.items_left,
                            ft.OutlinedButton(text="Clear completed", on_click=self.clear_clicked),
                        ],
                    ),
                ],
            ),
        ]
