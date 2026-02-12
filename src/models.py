from dataclasses import dataclass
from datetime import datetime
from enum import Enum


class Priority(Enum):
    LOW = "Низкий"
    MEDIUM = "Средний"
    HIGH = "Высокий"


@dataclass
class Task:
    id: int
    title: str
    description: str
    priority: Priority
    created_at: str
    completed: bool = False

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'priority': self.priority.value,
            'created_at': self.created_at,
            'completed': self.completed
        }

    @classmethod
    def from_dict(cls, data):
        priority = next(p for p in Priority if p.value == data['priority'])
        return cls(
            id=data['id'],
            title=data['title'],
            description=data['description'],
            priority=priority,
            created_at=data['created_at'],
            completed=data['completed']
        )