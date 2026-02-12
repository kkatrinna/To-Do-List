import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from tkinter.font import Font
from models import Task, Priority
from database import TaskDatabase


class TodoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("📋 Мой To-Do List")
        self.root.geometry("900x600")
        self.root.minsize(800, 500)

        # Иконка приложения (опционально)
        try:
            self.root.iconbitmap('icon.ico')
        except:
            pass

        # База данных
        self.db = TaskDatabase()

        # Текущая сортировка
        self.current_sort = 'priority'

        # Настройка стилей
        self.setup_styles()

        # Создание интерфейса
        self.create_widgets()

        # Загрузка задач
        self.refresh_task_list()

        # Настройка обработчика закрытия
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    def setup_styles(self):
        self.style = ttk.Style()
        self.style.theme_use('clam')

        # Цветовая схема
        self.colors = {
            'bg': '#f0f0f0',
            'fg': '#333333',
            'accent': '#4CAF50',
            'high': '#ff6b6b',
            'medium': '#ffd93d',
            'low': '#6bcf7f',
            'completed': '#a0a0a0'
        }

        self.root.configure(bg=self.colors['bg'])

        # Настройка шрифтов
        self.title_font = Font(family="Helvetica", size=16, weight="bold")
        self.normal_font = Font(family="Helvetica", size=10)
        self.task_font = Font(family="Helvetica", size=11)

    def create_widgets(self):
        # Основной контейнер
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Настройка весов для растягивания
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)

        # Заголовок
        title_label = ttk.Label(
            main_frame,
            text="📌 Управление задачами",
            font=self.title_font
        )
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))

        # === Левая панель - добавление задачи ===
        add_frame = ttk.LabelFrame(main_frame, text="➕ Добавить новую задачу", padding="10")
        add_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), padx=(0, 10), pady=(0, 10))
        add_frame.columnconfigure(1, weight=1)

        # Название задачи
        ttk.Label(add_frame, text="Название:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.title_entry = ttk.Entry(add_frame, width=40, font=self.normal_font)
        self.title_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(10, 0), pady=5)

        # Описание задачи
        ttk.Label(add_frame, text="Описание:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.desc_text = scrolledtext.ScrolledText(
            add_frame,
            width=40,
            height=4,
            font=self.normal_font,
            wrap=tk.WORD
        )
        self.desc_text.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=(10, 0), pady=5)

        # Приоритет
        ttk.Label(add_frame, text="Приоритет:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.priority_var = tk.StringVar(value="Средний")
        priority_combo = ttk.Combobox(
            add_frame,
            textvariable=self.priority_var,
            values=[p.value for p in Priority],
            state="readonly",
            width=20
        )
        priority_combo.grid(row=2, column=1, sticky=tk.W, padx=(10, 0), pady=5)

        # Кнопка добавления
        add_btn = ttk.Button(
            add_frame,
            text="✅ Добавить задачу",
            command=self.add_task,
            style='Accent.TButton'
        )
        add_btn.grid(row=3, column=1, sticky=tk.E, padx=(10, 0), pady=(15, 5))

        # === Правая панель - сортировка и статистика ===
        control_frame = ttk.Frame(main_frame)
        control_frame.grid(row=1, column=2, sticky=(tk.N, tk.W, tk.E), pady=(0, 10))

        # Сортировка
        sort_frame = ttk.LabelFrame(control_frame, text="📊 Сортировка", padding="10")
        sort_frame.pack(fill=tk.X)

        ttk.Label(sort_frame, text="Сортировать по:").pack(anchor=tk.W)

        self.sort_var = tk.StringVar(value="priority")
        sorts = [
            ("Приоритету", "priority"),
            ("Дате", "date"),
            ("Названию", "title")
        ]

        for text, value in sorts:
            ttk.Radiobutton(
                sort_frame,
                text=text,
                value=value,
                variable=self.sort_var,
                command=self.change_sort
            ).pack(anchor=tk.W, pady=2)

        # Статистика
        stats_frame = ttk.LabelFrame(control_frame, text="📈 Статистика", padding="10")
        stats_frame.pack(fill=tk.X, pady=(10, 0))

        self.stats_label = ttk.Label(stats_frame, text="Загрузка...", justify=tk.LEFT)
        self.stats_label.pack(anchor=tk.W)

        # === Список задач ===
        tasks_frame = ttk.LabelFrame(main_frame, text="📝 Мои задачи", padding="10")
        tasks_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S))
        tasks_frame.columnconfigure(0, weight=1)
        tasks_frame.rowconfigure(0, weight=1)

        # Canvas и Scrollbar для скролла
        canvas = tk.Canvas(tasks_frame, bg=self.colors['bg'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(tasks_frame, orient="vertical", command=canvas.yview)
        self.scrollable_frame = ttk.Frame(canvas)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Привязка колесика мыши
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        canvas.bind_all("<MouseWheel>", on_mousewheel)

    def add_task(self):
        title = self.title_entry.get().strip()
        if not title:
            messagebox.showwarning("Предупреждение", "Введите название задачи!")
            return

        description = self.desc_text.get("1.0", tk.END).strip()
        priority_value = self.priority_var.get()
        priority = next(p for p in Priority if p.value == priority_value)

        # Добавление в БД
        self.db.add_task(title, description, priority)

        # Очистка полей
        self.title_entry.delete(0, tk.END)
        self.desc_text.delete("1.0", tk.END)
        self.priority_var.set("Средний")

        # Обновление списка
        self.refresh_task_list()
        messagebox.showinfo("Успех", "Задача успешно добавлена!")

    def refresh_task_list(self):
        # Очистка списка
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        # Получение задач с сортировкой
        tasks = self.db.get_tasks(self.current_sort)

        if not tasks:
            empty_label = ttk.Label(
                self.scrollable_frame,
                text="🎉 Нет задач! Добавьте новую задачу.",
                font=self.normal_font
            )
            empty_label.pack(pady=50)
        else:
            for task in tasks:
                self.create_task_widget(task)

        # Обновление статистики
        self.update_stats()

    def create_task_widget(self, task):
        # Контейнер задачи
        task_frame = ttk.Frame(self.scrollable_frame)
        task_frame.pack(fill=tk.X, pady=5)

        # Определение цвета в зависимости от приоритета и статуса
        if task.completed:
            bg_color = self.colors['completed']
            fg_color = 'white'
        else:
            priority_colors = {
                Priority.HIGH: self.colors['high'],
                Priority.MEDIUM: self.colors['medium'],
                Priority.LOW: self.colors['low']
            }
            bg_color = priority_colors[task.priority]
            fg_color = 'black'

        # Внутренняя рамка с цветом приоритета
        inner_frame = tk.Frame(
            task_frame,
            bg=bg_color,
            relief=tk.RAISED,
            borderwidth=2
        )
        inner_frame.pack(fill=tk.X, padx=5)

        # Заголовок задачи
        title_label = tk.Label(
            inner_frame,
            text=f"{'✅ ' if task.completed else '📌 '}{task.title}",
            font=Font(family="Helvetica", size=11, weight="bold" if not task.completed else "normal"),
            bg=bg_color,
            fg=fg_color,
            anchor=tk.W
        )
        title_label.grid(row=0, column=0, sticky=tk.W, padx=10, pady=(10, 5))

        # Приоритет
        priority_label = tk.Label(
            inner_frame,
            text=f"Приоритет: {task.priority.value}",
            bg=bg_color,
            fg=fg_color,
            font=self.normal_font
        )
        priority_label.grid(row=0, column=1, sticky=tk.E, padx=10, pady=(10, 5))

        # Дата создания
        date_label = tk.Label(
            inner_frame,
            text=f"Создано: {task.created_at}",
            bg=bg_color,
            fg=fg_color,
            font=self.normal_font
        )
        date_label.grid(row=0, column=2, sticky=tk.E, padx=10, pady=(10, 5))

        # Описание (если есть)
        if task.description:
            desc_label = tk.Label(
                inner_frame,
                text=task.description[:100] + ("..." if len(task.description) > 100 else ""),
                bg=bg_color,
                fg=fg_color,
                font=self.normal_font,
                wraplength=500,
                justify=tk.LEFT,
                anchor=tk.W
            )
            desc_label.grid(row=1, column=0, columnspan=3, sticky=tk.W, padx=10, pady=(0, 10))

        # Кнопки управления
        btn_frame = tk.Frame(inner_frame, bg=bg_color)
        btn_frame.grid(row=2, column=0, columnspan=3, sticky=tk.E, padx=10, pady=(0, 10))

        # Кнопка выполнения
        complete_text = "✓ Выполнено" if not task.completed else "↩ Вернуть"
        complete_btn = tk.Button(
            btn_frame,
            text=complete_text,
            command=lambda: self.toggle_task(task.id),
            bg=bg_color,
            fg=fg_color,
            relief=tk.RAISED,
            borderwidth=1,
            cursor="hand2"
        )
        complete_btn.pack(side=tk.LEFT, padx=2)

        # Кнопка удаления
        delete_btn = tk.Button(
            btn_frame,
            text="✗ Удалить",
            command=lambda: self.delete_task(task.id),
            bg=bg_color,
            fg=fg_color,
            relief=tk.RAISED,
            borderwidth=1,
            cursor="hand2"
        )
        delete_btn.pack(side=tk.LEFT, padx=2)

    def toggle_task(self, task_id):
        self.db.toggle_complete(task_id)
        self.refresh_task_list()

    def delete_task(self, task_id):
        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите удалить задачу?"):
            self.db.delete_task(task_id)
            self.refresh_task_list()

    def change_sort(self):
        self.current_sort = self.sort_var.get()
        self.refresh_task_list()

    def update_stats(self):
        tasks = self.db.tasks
        total = len(tasks)
        completed = sum(1 for t in tasks if t.completed)
        active = total - completed

        high_priority = sum(1 for t in tasks if t.priority == Priority.HIGH and not t.completed)
        medium_priority = sum(1 for t in tasks if t.priority == Priority.MEDIUM and not t.completed)
        low_priority = sum(1 for t in tasks if t.priority == Priority.LOW and not t.completed)

        stats_text = f"""
Всего задач: {total}
✅ Выполнено: {completed}
⏳ Активных: {active}

По приоритетам:
🔴 Высокий: {high_priority}
🟡 Средний: {medium_priority}
🟢 Низкий: {low_priority}
        """

        self.stats_label.config(text=stats_text)

    def on_closing(self):
        if messagebox.askokcancel("Выход", "Вы хотите закрыть приложение?"):
            self.root.destroy()


def main():
    root = tk.Tk()
    app = TodoApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()