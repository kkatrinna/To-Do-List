import json
import os
from typing import List, Optional
from models import Task, Priority


class TaskDatabase:
    def __init__(self, file_path='data/tasks.json'):
        self.file_path = file_path
        self._ensure_data_dir()
        self.tasks = self._load_tasks()

    def _ensure_data_dir(self):
        os.makedirs(os.path.dirname(self.file_path), exist_ok=True)

    def _load_tasks(self) -> List[Task]:
        if not os.path.exists(self.file_path):
            return []

        try:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return [Task.from_dict(item) for item in data]
        except (json.JSONDecodeError, FileNotFoundError):
            return []

    def _save_tasks(self):
        with open(self.file_path, 'w', encoding='utf-8') as f:
            json.dump(
                [task.to_dict() for task in self.tasks],
                f,
                ensure_ascii=False,
                indent=2
            )

    def add_task(self, title: str, description: str, priority: Priority) -> Task:
        task_id = max([t.id for t in self.tasks], default=0) + 1
        from datetime import datetime
        task = Task(
            id=task_id,
            title=title,
            description=description,
            priority=priority,
            created_at=datetime.now().strftime("%Y-%m-%d %H:%M")
        )
        self.tasks.append(task)
        self._save_tasks()
        return task

    def delete_task(self, task_id: int):
        self.tasks = [t for t in self.tasks if t.id != task_id]
        self._save_tasks()

    def toggle_complete(self, task_id: int):
        for task in self.tasks:
            if task.id == task_id:
                task.completed = not task.completed
                break
        self._save_tasks()

    def get_tasks(self, sort_by: str = 'priority') -> List[Task]:
        if sort_by == 'priority':
            priority_order = {Priority.HIGH: 0, Priority.MEDIUM: 1, Priority.LOW: 2}
            return sorted(
                self.tasks,
                key=lambda x: (priority_order[x.priority], x.created_at, x.title)
            )
        elif sort_by == 'date':
            return sorted(self.tasks, key=lambda x: x.created_at, reverse=True)
        elif sort_by == 'title':
            return sorted(self.tasks, key=lambda x: x.title.lower())
        return self.tasks