"""Пользовательский интерфейс (<<UI>>): ChildWindow и ParentWindow.

Реализованы все 7 экранов строго по макетам и диаграмме состояний UI:
- Окно 1: Выбор профиля (1. Выбор профиля.pdf)
- Окно 2: Выбор направления (3. Выбор направления.pdf)
- Окно 3: Окно задания (4. Окно задания.pdf)
- Окно 4: Результат: верно (5. Результат верно.pdf)
- Окно 5: Результат: неверно (7. Результат неверно.png)
- Окно 6: Просмотр прогресса — родитель (6. Просмотр прогресса.png)
- Окно 7: Добавление профиля (2. Добавление ребенка.jpg)

Все места, где макеты требуют данных или методов, отсутствующих в базовой
диаграмме классов, явно прокомментированы и отражены в интерфейсе.
"""
from __future__ import annotations

import tkinter as tk
from tkinter import messagebox
from typing import Callable, List, Optional

from models import Attempt, ChildProfile, Direction, Progress
from services import ExerciseService, LearningService, ProgressService
from tasks import ChoiceTask, LogicTask, Task

BG_CREAM = "#FFFDF5"
BG_WHITE = "#FFFFFF"
BORDER_COLOR = "#DDD8CE"
PRIMARY_BLUE = "#3B5BDB"
PRIMARY_BLUE_LIGHT = "#EEF2FF"
TEXT_DARK = "#252B42"
TEXT_MUTED = "#737A8C"
GREEN = "#1F7A4D"
RED = "#B83227"
ORANGE = "#C95B12"
PURPLE = "#8B3EA8"

PROFILE_COLORS = [PRIMARY_BLUE, ORANGE, GREEN, RED, PURPLE]


class ChildWindow:
    """<<UI>> Окно работы ребёнка (окна 1, 2, 3, 4, 5, 7 по диаграмме состояний).

    Обязательные методы из базовой диаграммы классов:
    + showProfiles(children: List<ChildProfile>): void
    + showDirections(directions: List<Direction>): void
    + showTask(task: Task): void
    + showResult(attempt: Attempt): void
    + onChildSelected(child: ChildProfile): void
    + onDirectionSelected(direction: Direction): void
    + onAnswerSubmitted(answer: String): void
    + onNextClicked(): void
    """

    def __init__(
        self,
        root: tk.Tk,
        learningService: LearningService,
        exerciseService: ExerciseService,
        on_open_parent_mode: Optional[Callable[[], None]] = None,
    ) -> None:
        self.root: tk.Tk = root
        self.learningService: LearningService = learningService
        self.exerciseService: ExerciseService = exerciseService
        # [ОШИБКА МОДЕЛИ]: На базовой диаграмме классов нет связи ChildWindow -> ParentWindow
        # и нет метода перехода в режим родителя. Колбэк передаётся из App для работы переходов UI.
        self._on_open_parent_mode = on_open_parent_mode

        self._current_child: Optional[ChildProfile] = None
        self._current_direction: Optional[Direction] = None
        self._current_task: Optional[Task] = None
        self._selected_option: Optional[str] = None
        self._task_counter: int = 0

        self.container = tk.Frame(self.root, bg=BG_CREAM)

    def mount(self) -> None:
        self.container.pack(fill="both", expand=True)
        self.showProfiles(self.learningService.getChildProfiles())

    def unmount(self) -> None:
        self.container.pack_forget()

    def _clear(self) -> None:
        for w in self.container.winfo_children():
            w.destroy()

    def _build_header(self, right_builder: Optional[Callable[[tk.Frame], None]] = None) -> None:
        header = tk.Frame(
            self.container,
            bg=BG_WHITE,
            height=58,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
        )
        header.pack(fill="x", side="top")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="Обучающая система",
            font=("Segoe UI", 14, "bold"),
            fg=PRIMARY_BLUE,
            bg=BG_WHITE,
        ).pack(side="left", padx=24)

        if right_builder is not None:
            right_frame = tk.Frame(header, bg=BG_WHITE)
            right_frame.pack(side="right", padx=24)
            right_builder(right_frame)

    # ------------------------------------------------------------------
    # Окно 1: Выбор профиля (1. Выбор профиля.pdf)
    # ------------------------------------------------------------------
    def showProfiles(self, children: List[ChildProfile]) -> None:
        self._clear()

        def build_right(frame: tk.Frame) -> None:
            tk.Button(
                frame,
                text="Режим родителя",
                font=("Segoe UI", 10, "bold"),
                fg=PRIMARY_BLUE,
                bg=BG_WHITE,
                activebackground=PRIMARY_BLUE_LIGHT,
                relief="solid",
                bd=1,
                padx=14,
                pady=6,
                cursor="hand2",
                command=self._open_parent_mode,
            ).pack(side="right")

        self._build_header(build_right)

        body = tk.Frame(self.container, bg=BG_CREAM)
        body.pack(fill="both", expand=True, padx=40, pady=36)

        tk.Label(
            body,
            text="Кто сегодня занимается?",
            font=("Segoe UI", 22, "bold"),
            fg=TEXT_DARK,
            bg=BG_CREAM,
        ).pack(pady=(10, 30))

        cards_row = tk.Frame(body, bg=BG_CREAM)
        cards_row.pack()

        for idx, child in enumerate(children):
            color = PROFILE_COLORS[idx % len(PROFILE_COLORS)]
            card = tk.Frame(
                cards_row,
                bg=BG_WHITE,
                width=185,
                height=210,
                highlightbackground=BORDER_COLOR,
                highlightthickness=1,
                cursor="hand2",
            )
            card.pack(side="left", padx=14, pady=10)
            card.pack_propagate(False)

            cv = tk.Canvas(card, width=74, height=74, bg=BG_WHITE, highlightthickness=0, cursor="hand2")
            cv.create_oval(4, 4, 70, 70, fill=color, outline="")
            letter = child.name[0].upper() if child.name else "?"
            cv.create_text(37, 37, text=letter, fill=BG_WHITE, font=("Segoe UI", 24, "bold"))
            cv.pack(pady=(26, 10))

            lbl_name = tk.Label(card, text=child.name, font=("Segoe UI", 14, "bold"), fg=TEXT_DARK, bg=BG_WHITE, cursor="hand2")
            lbl_name.pack()

            lbl_age = tk.Label(card, text=f"{child.age} лет", font=("Segoe UI", 11), fg=TEXT_MUTED, bg=BG_WHITE, cursor="hand2")
            lbl_age.pack(pady=(4, 0))

            for widget in (card, cv, lbl_name, lbl_age):
                widget.bind("<Button-1>", lambda _e, c=child: self.onChildSelected(c))

        # Карточка «+ Добавить профиль» (переход на Окно 7)
        add_card = tk.Frame(
            cards_row,
            bg=BG_WHITE,
            width=185,
            height=210,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
            cursor="hand2",
        )
        add_card.pack(side="left", padx=14, pady=10)
        add_card.pack_propagate(False)

        cv_add = tk.Canvas(add_card, width=74, height=74, bg=BG_WHITE, highlightthickness=0, cursor="hand2")
        cv_add.create_oval(4, 4, 70, 70, fill=PRIMARY_BLUE_LIGHT, outline=PRIMARY_BLUE, width=2)
        cv_add.create_text(37, 35, text="+", fill=PRIMARY_BLUE, font=("Segoe UI", 28, "bold"))
        cv_add.pack(pady=(26, 12))

        lbl_add = tk.Label(add_card, text="Добавить профиль", font=("Segoe UI", 12, "bold"), fg=PRIMARY_BLUE, bg=BG_WHITE, cursor="hand2")
        lbl_add.pack()

        for widget in (add_card, cv_add, lbl_add):
            widget.bind("<Button-1>", lambda _e: self._show_add_profile_screen())

    # ------------------------------------------------------------------
    # Окно 7: Добавление профиля (2. Добавление ребенка.jpg)
    # ------------------------------------------------------------------
    def _show_add_profile_screen(self) -> None:
        """[ОШИБКА МОДЕЛИ]: На базовой диаграмме классов в ChildWindow нет метода
        отображения окна добавления профиля, в Storage нет saveChild(), а в ChildProfile нет поля color.
        """
        self._clear()
        self._build_header()

        wrapper = tk.Frame(self.container, bg=BG_CREAM)
        wrapper.pack(fill="both", expand=True)

        card = tk.Frame(
            wrapper,
            bg=BG_WHITE,
            width=540,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
            padx=36,
            pady=24,
        )
        card.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(card, text="Новый профиль", font=("Segoe UI", 20, "bold"), fg=TEXT_DARK, bg=BG_WHITE).pack(pady=(0, 12))

        selected_color = tk.StringVar(value=PROFILE_COLORS[0])
        selected_age = tk.IntVar(value=6)
        name_var = tk.StringVar(value="")

        avatar_cv = tk.Canvas(card, width=72, height=72, bg=BG_WHITE, highlightthickness=0)
        avatar_cv.pack(pady=(0, 12))

        def redraw_avatar(*_args) -> None:
            avatar_cv.delete("all")
            avatar_cv.create_oval(4, 4, 68, 68, fill=selected_color.get(), outline="")
            ch = name_var.get().strip()[:1].upper() or "?"
            avatar_cv.create_text(36, 36, text=ch, fill=BG_WHITE, font=("Segoe UI", 24, "bold"))

        redraw_avatar()
        name_var.trace_add("write", redraw_avatar)

        tk.Label(card, text="Имя ребёнка", font=("Segoe UI", 10, "bold"), fg=TEXT_DARK, bg=BG_WHITE, anchor="w").pack(fill="x")
        name_entry = tk.Entry(
            card,
            textvariable=name_var,
            font=("Segoe UI", 12),
            relief="solid",
            bd=1,
            highlightthickness=1,
            highlightcolor=PRIMARY_BLUE,
        )
        name_entry.pack(fill="x", ipady=6, pady=(4, 14))

        tk.Label(card, text="Возраст", font=("Segoe UI", 10, "bold"), fg=TEXT_DARK, bg=BG_WHITE, anchor="w").pack(fill="x")
        ages_row = tk.Frame(card, bg=BG_WHITE)
        ages_row.pack(fill="x", pady=(6, 4))

        age_buttons: dict[int, tk.Button] = {}

        def pick_age(age_val: int) -> None:
            selected_age.set(age_val)
            for a, b in age_buttons.items():
                if a == age_val:
                    b.configure(bg=PRIMARY_BLUE_LIGHT, fg=PRIMARY_BLUE, highlightbackground=PRIMARY_BLUE)
                else:
                    b.configure(bg=BG_WHITE, fg=TEXT_DARK, highlightbackground=BORDER_COLOR)

        for age_val in range(4, 11):
            btn = tk.Button(
                ages_row,
                text=str(age_val),
                width=4,
                font=("Segoe UI", 11, "bold"),
                relief="solid",
                bd=1,
                cursor="hand2",
                command=lambda v=age_val: pick_age(v),
            )
            btn.pack(side="left", padx=4, ipady=4)
            age_buttons[age_val] = btn
        pick_age(6)

        tk.Label(
            card,
            text="Возраст нужен, чтобы подбирать подходящие задания",
            font=("Segoe UI", 9),
            fg=TEXT_MUTED,
            bg=BG_WHITE,
            anchor="w",
        ).pack(fill="x", pady=(2, 12))

        tk.Label(card, text="Цвет профиля", font=("Segoe UI", 10, "bold"), fg=TEXT_DARK, bg=BG_WHITE, anchor="w").pack(fill="x")
        colors_row = tk.Frame(card, bg=BG_WHITE)
        colors_row.pack(fill="x", pady=(6, 18))

        color_canvases: list[tuple[str, tk.Canvas]] = []

        def pick_color(col: str) -> None:
            selected_color.set(col)
            for c_val, c_cv in color_canvases:
                c_cv.delete("all")
                if c_val == col:
                    c_cv.create_oval(2, 2, 34, 34, outline=PRIMARY_BLUE, width=2)
                c_cv.create_oval(6, 6, 30, 30, fill=c_val, outline="")
            redraw_avatar()

        for col in PROFILE_COLORS:
            c_cv = tk.Canvas(colors_row, width=36, height=36, bg=BG_WHITE, highlightthickness=0, cursor="hand2")
            c_cv.pack(side="left", padx=4)
            c_cv.bind("<Button-1>", lambda _e, c=col: pick_color(c))
            color_canvases.append((col, c_cv))
        pick_color(PROFILE_COLORS[0])

        btn_row = tk.Frame(card, bg=BG_WHITE)
        btn_row.pack(fill="x", pady=(4, 0))

        def on_save_clicked() -> None:
            name = name_var.get().strip()
            age = selected_age.get()
            if not name or not age:
                messagebox.showwarning("Проверка полей", "Введите имя и выберите возраст ребёнка.")
                return

            print(
                "[ОШИБКА МОДЕЛИ -> Окно 7] Невозможно сохранить новый профиль "
                f"('{name}', {age} лет, цвет={selected_color.get()}): "
                "в Storage нет метода saveChild(), в ChildProfile нет атрибута color."
            )
            messagebox.showwarning(
                "Ограничение объектной модели",
                "Невозможно сохранить новый профиль строго по базовой диаграмме классов:\n"
                "1) В классе Storage отсутствует метод saveChild(child: ChildProfile).\n"
                "2) В классе ChildProfile отсутствует атрибут «цвет профиля».\n"
                "3) В ChildWindow и LearningService нет метода добавления профиля.\n\n"
                "Переход обратно к выбору профиля (Окно 1).",
            )
            self.showProfiles(self.learningService.getChildProfiles())

        tk.Button(
            btn_row,
            text="Сохранить профиль",
            font=("Segoe UI", 11, "bold"),
            fg=BG_WHITE,
            bg=PRIMARY_BLUE,
            activebackground="#2F4BC4",
            activeforeground=BG_WHITE,
            relief="flat",
            padx=18,
            pady=10,
            cursor="hand2",
            command=on_save_clicked,
        ).pack(side="left", expand=True, fill="x", padx=(0, 8))

        tk.Button(
            btn_row,
            text="Отмена",
            font=("Segoe UI", 11, "bold"),
            fg=PRIMARY_BLUE,
            bg=BG_WHITE,
            activebackground=PRIMARY_BLUE_LIGHT,
            relief="solid",
            bd=1,
            padx=18,
            pady=10,
            cursor="hand2",
            command=lambda: self.showProfiles(self.learningService.getChildProfiles()),
        ).pack(side="left", expand=True, fill="x", padx=(8, 0))

    # ------------------------------------------------------------------
    # Окно 2: Выбор направления (3. Выбор направления.pdf)
    # ------------------------------------------------------------------
    def showDirections(self, directions: List[Direction]) -> None:
        self._clear()
        child = self._current_child

        def build_right(frame: tk.Frame) -> None:
            if child is not None:
                cv = tk.Canvas(frame, width=32, height=32, bg=BG_WHITE, highlightthickness=0)
                cv.create_oval(2, 2, 30, 30, fill=PRIMARY_BLUE, outline="")
                cv.create_text(16, 16, text=child.name[:1].upper(), fill=BG_WHITE, font=("Segoe UI", 11, "bold"))
                cv.pack(side="left", padx=(0, 8))

                # [ОШИБКА МОДЕЛИ]: ChildWindow не связан с ProgressService/Storage,
                # поэтому не имеет доступа к сумме баллов (Progress.totalScore).
                tk.Label(
                    frame,
                    text=f"{child.name}   Баллы: н/д*",
                    font=("Segoe UI", 10, "bold"),
                    fg=TEXT_DARK,
                    bg=BG_WHITE,
                ).pack(side="left", padx=(0, 14))

            tk.Button(
                frame,
                text="Сменить профиль",
                font=("Segoe UI", 10),
                fg=PRIMARY_BLUE,
                bg=BG_WHITE,
                relief="solid",
                bd=1,
                padx=12,
                pady=5,
                cursor="hand2",
                command=lambda: self.showProfiles(self.learningService.getChildProfiles()),
            ).pack(side="left")

        self._build_header(build_right)

        body = tk.Frame(self.container, bg=BG_CREAM)
        body.pack(fill="both", expand=True, padx=40, pady=24)

        tk.Label(body, text="Что будем изучать?", font=("Segoe UI", 22, "bold"), fg=TEXT_DARK, bg=BG_CREAM).pack(anchor="w")
        tk.Label(
            body,
            text="Выбери тему - мы подберём подходящее задание",
            font=("Segoe UI", 11),
            fg=TEXT_MUTED,
            bg=BG_CREAM,
        ).pack(anchor="w", pady=(4, 18))

        grid = tk.Frame(body, bg=BG_CREAM)
        grid.pack(fill="both", expand=True)

        badge_colors = [PRIMARY_BLUE, GREEN, PURPLE, ORANGE, RED]
        for idx, direction in enumerate(directions):
            r, c = divmod(idx, 3)
            card = tk.Frame(
                grid,
                bg=BG_WHITE,
                width=270,
                height=130,
                highlightbackground=BORDER_COLOR,
                highlightthickness=1,
                padx=16,
                pady=14,
                cursor="hand2",
            )
            card.grid(row=r, column=c, padx=10, pady=10, sticky="nsew")
            card.grid_propagate(False)

            top = tk.Frame(card, bg=BG_WHITE)
            top.pack(fill="x")

            icon_cv = tk.Canvas(top, width=40, height=40, bg=BG_WHITE, highlightthickness=0, cursor="hand2")
            icon_cv.create_oval(2, 2, 38, 38, fill=badge_colors[idx % len(badge_colors)], outline="")
            icon_cv.create_text(20, 20, text=direction.name[:1].upper(), fill=BG_WHITE, font=("Segoe UI", 14, "bold"))
            icon_cv.pack(side="left", padx=(0, 12))

            lbl_dir = tk.Label(top, text=direction.name, font=("Segoe UI", 13, "bold"), fg=TEXT_DARK, bg=BG_WHITE, cursor="hand2")
            lbl_dir.pack(side="left")

            level_txt = child.level if child else 1
            lbl_prog = tk.Label(
                card,
                text=f"Уровень {level_txt} · выполнено: н/д*",
                font=("Segoe UI", 10),
                fg=TEXT_MUTED,
                bg=BG_WHITE,
                anchor="w",
                cursor="hand2",
            )
            lbl_prog.pack(fill="x", pady=(18, 0))

            for w in (card, top, icon_cv, lbl_dir, lbl_prog):
                w.bind("<Button-1>", lambda _e, d=direction: self.onDirectionSelected(d))

        tk.Label(
            body,
            text="* Ошибка модели: ChildWindow не связан с ProgressService/Storage, поэтому баллы и число выполненных заданий недоступны.",
            font=("Segoe UI", 9, "italic"),
            fg=TEXT_MUTED,
            bg=BG_CREAM,
        ).pack(anchor="w", pady=(8, 0))

    # ------------------------------------------------------------------
    # Окно 3: Окно задания (4. Окно задания.pdf)
    # ------------------------------------------------------------------
    def showTask(self, task: Task) -> None:
        self._clear()
        self._current_task = task
        self._selected_option = None

        def build_right(frame: tk.Frame) -> None:
            tk.Label(
                frame,
                text=f"{task.direction.name} · Уровень {task.difficulty}",
                font=("Segoe UI", 10, "bold"),
                fg=TEXT_DARK,
                bg=BG_WHITE,
            ).pack(side="left", padx=(0, 14))

            tk.Label(
                frame,
                text=f"Задание {self._task_counter} из 5",
                font=("Segoe UI", 10),
                fg=TEXT_MUTED,
                bg=BG_WHITE,
            ).pack(side="left", padx=(0, 14))

            tk.Button(
                frame,
                text="Назад к темам",
                font=("Segoe UI", 10),
                fg=PRIMARY_BLUE,
                bg=BG_WHITE,
                relief="solid",
                bd=1,
                padx=12,
                pady=5,
                cursor="hand2",
                command=self._back_to_directions,
            ).pack(side="left")

        self._build_header(build_right)

        body = tk.Frame(self.container, bg=BG_CREAM)
        body.pack(fill="both", expand=True)

        card = tk.Frame(
            body,
            bg=BG_WHITE,
            width=660,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
            padx=36,
            pady=28,
        )
        card.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(
            card,
            text=task.question,
            font=("Segoe UI", 18, "bold"),
            fg=TEXT_DARK,
            bg=BG_WHITE,
            wraplength=580,
        ).pack(pady=(0, 18))

        # Визуальный блок 5 яблок строго по макету 4. Окно задания.pdf
        # [ОШИБКА МОДЕЛИ]: В классе Task нет поля для хранения картинки/иллюстрации.
        if "яблок" in task.question.lower():
            apples_cv = tk.Canvas(card, width=420, height=90, bg=BG_WHITE, highlightthickness=0)
            apples_cv.pack(pady=(0, 20))
            for i in range(5):
                x = 25 + i * 78
                apples_cv.create_oval(x, 26, x + 52, 78, fill=RED, outline="")
                apples_cv.create_arc(x + 24, 12, x + 46, 36, start=70, extent=110, style="arc", outline=GREEN, width=4)

        answer_var = tk.StringVar(value="")

        if isinstance(task, ChoiceTask):
            opts_frame = tk.Frame(card, bg=BG_WHITE)
            opts_frame.pack(pady=(6, 22))
            opt_buttons: dict[str, tk.Button] = {}

            def select_opt(opt: str) -> None:
                self._selected_option = opt
                answer_var.set(opt)
                for text_val, btn in opt_buttons.items():
                    if text_val == opt:
                        btn.configure(bg=PRIMARY_BLUE_LIGHT, fg=PRIMARY_BLUE, highlightbackground=PRIMARY_BLUE)
                    else:
                        btn.configure(bg=BG_WHITE, fg=TEXT_DARK, highlightbackground=BORDER_COLOR)

            for opt in task.options:
                btn = tk.Button(
                    opts_frame,
                    text=opt,
                    width=10,
                    font=("Segoe UI", 15, "bold"),
                    fg=TEXT_DARK,
                    bg=BG_WHITE,
                    relief="solid",
                    bd=1,
                    pady=10,
                    cursor="hand2",
                    command=lambda o=opt: select_opt(o),
                )
                btn.pack(side="left", padx=8)
                opt_buttons[opt] = btn
        elif isinstance(task, LogicTask):
            tk.Label(
                card,
                text="Введите последовательность через запятую (макет LogicTask отсутствует в ЛР1):",
                font=("Segoe UI", 10),
                fg=TEXT_MUTED,
                bg=BG_WHITE,
            ).pack(pady=(0, 8))
            tk.Entry(card, textvariable=answer_var, font=("Segoe UI", 13), width=32, relief="solid", bd=1).pack(ipady=6, pady=(0, 20))

        def submit() -> None:
            ans = answer_var.get().strip()
            if not ans:
                messagebox.showinfo("Выбор ответа", "Выберите или введите ответ перед отправкой.")
                return
            self.onAnswerSubmitted(ans)

        tk.Button(
            card,
            text="Ответить",
            font=("Segoe UI", 12, "bold"),
            fg=BG_WHITE,
            bg=PRIMARY_BLUE,
            activebackground="#2F4BC4",
            activeforeground=BG_WHITE,
            relief="flat",
            padx=36,
            pady=10,
            cursor="hand2",
            command=submit,
        ).pack()

    # ------------------------------------------------------------------
    # Окна 4 и 5: Результат: верно / неверно (5. Результат верно.pdf, 7. Результат неверно.png)
    # ------------------------------------------------------------------
    def showResult(self, attempt: Attempt) -> None:
        self._clear()
        self._build_header()

        body = tk.Frame(self.container, bg=BG_CREAM)
        body.pack(fill="both", expand=True)

        card = tk.Frame(
            body,
            bg=BG_WHITE,
            width=560,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
            padx=40,
            pady=36,
        )
        card.place(relx=0.5, rely=0.5, anchor="center")

        icon_cv = tk.Canvas(card, width=82, height=82, bg=BG_WHITE, highlightthickness=0)
        icon_cv.pack(pady=(0, 14))

        btn_row = tk.Frame(card, bg=BG_WHITE)

        if attempt.isCorrect:
            icon_cv.create_oval(4, 4, 78, 78, fill=GREEN, outline="")
            icon_cv.create_text(41, 41, text="✓", fill=BG_WHITE, font=("Segoe UI", 34, "bold"))

            tk.Label(card, text="Верно! Молодец!", font=("Segoe UI", 24, "bold"), fg=GREEN, bg=BG_WHITE).pack()
            tk.Label(
                card,
                text=f"+{attempt.score} баллов · Прогресс по теме: н/д (нет связи Attempt → Progress)",
                font=("Segoe UI", 11),
                fg=TEXT_MUTED,
                bg=BG_WHITE,
            ).pack(pady=(10, 26))

            btn_row.pack(fill="x")
            tk.Button(
                btn_row,
                text="Следующее задание",
                font=("Segoe UI", 11, "bold"),
                fg=BG_WHITE,
                bg=PRIMARY_BLUE,
                relief="flat",
                padx=20,
                pady=10,
                cursor="hand2",
                command=self.onNextClicked,
            ).pack(side="left", expand=True, fill="x", padx=(0, 8))

            tk.Button(
                btn_row,
                text="Закончить занятие",
                font=("Segoe UI", 11, "bold"),
                fg=PRIMARY_BLUE,
                bg=BG_WHITE,
                relief="solid",
                bd=1,
                padx=20,
                pady=10,
                cursor="hand2",
                command=self._back_to_directions,
            ).pack(side="left", expand=True, fill="x", padx=(8, 0))
        else:
            icon_cv.create_oval(4, 4, 78, 78, fill=RED, outline="")
            icon_cv.create_text(41, 41, text="✕", fill=BG_WHITE, font=("Segoe UI", 32, "bold"))

            tk.Label(card, text="Ответ неверный", font=("Segoe UI", 24, "bold"), fg=RED, bg=BG_WHITE).pack()
            tk.Label(
                card,
                text="Правильный ответ: н/д (в Attempt нет ссылки на Task).\nНичего страшного — попробуй ещё раз!",
                font=("Segoe UI", 11),
                fg=TEXT_MUTED,
                bg=BG_WHITE,
                justify="center",
            ).pack(pady=(10, 26))

            btn_row.pack(fill="x")
            tk.Button(
                btn_row,
                text="Повторить задание",
                font=("Segoe UI", 11, "bold"),
                fg=BG_WHITE,
                bg=PRIMARY_BLUE,
                relief="flat",
                padx=20,
                pady=10,
                cursor="hand2",
                command=self._repeat_task,
            ).pack(side="left", expand=True, fill="x", padx=(0, 8))

            tk.Button(
                btn_row,
                text="Следующее упражнение",
                font=("Segoe UI", 11, "bold"),
                fg=PRIMARY_BLUE,
                bg=BG_WHITE,
                relief="solid",
                bd=1,
                padx=20,
                pady=10,
                cursor="hand2",
                command=self.onNextClicked,
            ).pack(side="left", expand=True, fill="x", padx=(8, 0))

    # ------------------------------------------------------------------
    # Обработчики событий из базовой диаграммы классов
    # ------------------------------------------------------------------
    def onChildSelected(self, child: ChildProfile) -> None:
        self._current_child = child
        directions = self.learningService.getAvailableDirections(child)
        self.showDirections(directions)

    def onDirectionSelected(self, direction: Direction) -> None:
        if self._current_child is None:
            return
        self._current_direction = direction
        self._task_counter = 1
        task = self.learningService.getNextTask(self._current_child, direction)
        if task is None:
            messagebox.showinfo("Нет заданий", f"Для направления «{direction.name}» нет подходящих заданий.")
            return
        self.showTask(task)

    def onAnswerSubmitted(self, answer: str) -> None:
        if self._current_child is None or self._current_task is None:
            return
        attempt = self.exerciseService.submitAnswer(self._current_child, self._current_task, answer)
        self.showResult(attempt)

    def onNextClicked(self) -> None:
        if self._current_child is None or self._current_direction is None:
            return
        self._task_counter += 1
        task = self.learningService.getNextTask(self._current_child, self._current_direction)
        if task is None:
            self._back_to_directions()
            return
        self.showTask(task)

    def _repeat_task(self) -> None:
        if self._current_task is not None:
            self.showTask(self._current_task)

    def _back_to_directions(self) -> None:
        if self._current_child is not None:
            self.showDirections(self.learningService.getAvailableDirections(self._current_child))

    def _open_parent_mode(self) -> None:
        if self._on_open_parent_mode is not None:
            self._on_open_parent_mode()


class ParentWindow:
    """<<UI>> Окно просмотра прогресса родителем (Окно 6: 6. Просмотр прогресса.png).

    Обязательные методы из базовой диаграммы классов:
    + showProfiles(children: List<ChildProfile>): void
    + showProgress(progress: List<Progress>): void
    + showHistory(history: List<Attempt>): void
    + onChildSelected(child: ChildProfile): void
    """

    def __init__(
        self,
        root: tk.Tk,
        progressService: ProgressService,
        on_exit_parent_mode: Optional[Callable[[], None]] = None,
    ) -> None:
        self.root: tk.Tk = root
        self.progressService: ProgressService = progressService
        self._on_exit_parent_mode = on_exit_parent_mode

        self._children: List[ChildProfile] = []
        self._selected_child: Optional[ChildProfile] = None

        self.container = tk.Frame(self.root, bg=BG_CREAM)
        self._profiles_bar: Optional[tk.Frame] = None
        self._kpi_frame: Optional[tk.Frame] = None
        self._progress_panel: Optional[tk.Frame] = None
        self._history_panel: Optional[tk.Frame] = None

    def mount(self) -> None:
        self.container.pack(fill="both", expand=True)
        self._build_layout()
        children = self.progressService.getChildProfiles()
        self.showProfiles(children)
        if children:
            self.onChildSelected(children[0])

    def unmount(self) -> None:
        self.container.pack_forget()

    def _build_layout(self) -> None:
        for w in self.container.winfo_children():
            w.destroy()

        header = tk.Frame(self.container, bg=BG_WHITE, height=58, highlightbackground=BORDER_COLOR, highlightthickness=1)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)

        tk.Label(header, text="Обучающая система", font=("Segoe UI", 14, "bold"), fg=PRIMARY_BLUE, bg=BG_WHITE).pack(side="left", padx=24)

        right = tk.Frame(header, bg=BG_WHITE)
        right.pack(side="right", padx=24)
        tk.Label(right, text="Режим родителя", font=("Segoe UI", 10, "bold"), fg=TEXT_DARK, bg=BG_WHITE).pack(side="left", padx=(0, 14))
        tk.Button(
            right,
            text="Выйти",
            font=("Segoe UI", 10, "bold"),
            fg=PRIMARY_BLUE,
            bg=BG_WHITE,
            relief="solid",
            bd=1,
            padx=14,
            pady=5,
            cursor="hand2",
            command=self._exit_parent_mode,
        ).pack(side="left")

        body = tk.Frame(self.container, bg=BG_CREAM)
        body.pack(fill="both", expand=True, padx=28, pady=18)

        self._profiles_bar = tk.Frame(body, bg=BG_CREAM)
        self._profiles_bar.pack(fill="x", pady=(0, 14))

        self._kpi_frame = tk.Frame(body, bg=BG_CREAM)
        self._kpi_frame.pack(fill="x", pady=(0, 16))

        columns = tk.Frame(body, bg=BG_CREAM)
        columns.pack(fill="both", expand=True)

        self._progress_panel = tk.Frame(columns, bg=BG_WHITE, highlightbackground=BORDER_COLOR, highlightthickness=1, padx=20, pady=16)
        self._progress_panel.pack(side="left", fill="both", expand=True, padx=(0, 10))

        self._history_panel = tk.Frame(columns, bg=BG_WHITE, highlightbackground=BORDER_COLOR, highlightthickness=1, padx=20, pady=16)
        self._history_panel.pack(side="left", fill="both", expand=True, padx=(10, 0))

    def showProfiles(self, children: List[ChildProfile]) -> None:
        self._children = children
        if self._profiles_bar is None:
            return
        for w in self._profiles_bar.winfo_children():
            w.destroy()

        tk.Label(self._profiles_bar, text="Профиль ребёнка:", font=("Segoe UI", 11), fg=TEXT_MUTED, bg=BG_CREAM).pack(side="left", padx=(0, 12))

        for child in children:
            is_sel = self._selected_child is not None and self._selected_child.id == child.id
            tk.Button(
                self._profiles_bar,
                text=child.name,
                font=("Segoe UI", 11, "bold"),
                fg=BG_WHITE if is_sel else TEXT_DARK,
                bg=PRIMARY_BLUE if is_sel else BG_WHITE,
                relief="solid",
                bd=1,
                padx=16,
                pady=5,
                cursor="hand2",
                command=lambda c=child: self.onChildSelected(c),
            ).pack(side="left", padx=5)

    def showProgress(self, progress: List[Progress]) -> None:
        if self._kpi_frame is None or self._progress_panel is None:
            return
        for w in self._kpi_frame.winfo_children():
            w.destroy()
        for w in self._progress_panel.winfo_children():
            w.destroy()

        total_completed = sum(p.completedCount for p in progress)
        total_correct = sum(p.correctCount for p in progress)
        total_score = sum(p.totalScore for p in progress)
        pct = int(round((total_correct / total_completed) * 100)) if total_completed > 0 else 0

        kpis = [
            (str(total_completed), "выполнено заданий"),
            (f"{pct}%", "верных ответов"),
            (str(total_score), "набрано баллов"),
        ]
        for idx, (val, caption) in enumerate(kpis):
            card = tk.Frame(self._kpi_frame, bg=BG_WHITE, highlightbackground=BORDER_COLOR, highlightthickness=1, padx=20, pady=14)
            card.pack(side="left", fill="x", expand=True, padx=(0 if idx == 0 else 8, 0 if idx == 2 else 8))
            tk.Label(card, text=val, font=("Segoe UI", 24, "bold"), fg=TEXT_DARK, bg=BG_WHITE, anchor="w").pack(fill="x")
            tk.Label(card, text=caption, font=("Segoe UI", 10), fg=TEXT_MUTED, bg=BG_WHITE, anchor="w").pack(fill="x")

        tk.Label(self._progress_panel, text="Прогресс по темам", font=("Segoe UI", 15, "bold"), fg=TEXT_DARK, bg=BG_WHITE, anchor="w").pack(fill="x", pady=(0, 12))

        for p in progress:
            row = tk.Frame(self._progress_panel, bg=BG_WHITE)
            row.pack(fill="x", pady=7)

            tk.Label(row, text=p.direction.name, font=("Segoe UI", 10, "bold"), fg=TEXT_DARK, bg=BG_WHITE, width=16, anchor="w").pack(side="left")

            ratio = min(p.completedCount / 10.0, 1.0)
            if p.completedCount == 0:
                status, bar_color = "Не начата", BORDER_COLOR
            elif ratio >= 0.8:
                status, bar_color = "Освоена", GREEN
            elif p.incorrectCount >= p.correctCount:
                status, bar_color = "Требует повторения", RED
            else:
                status, bar_color = "Осваивается", PRIMARY_BLUE

            bar = tk.Canvas(row, width=150, height=12, bg=BG_WHITE, highlightthickness=0)
            bar.create_rectangle(0, 2, 150, 10, fill="#ECE7DC", outline="")
            if ratio > 0:
                bar.create_rectangle(0, 2, int(150 * ratio), 10, fill=bar_color, outline="")
            bar.pack(side="left", padx=10)

            tk.Label(row, text=status, font=("Segoe UI", 10, "bold"), fg=bar_color if bar_color != BORDER_COLOR else TEXT_MUTED, bg=BG_WHITE, anchor="w").pack(side="left")

    def showHistory(self, history: List[Attempt]) -> None:
        if self._history_panel is None:
            return
        for w in self._history_panel.winfo_children():
            w.destroy()

        tk.Label(self._history_panel, text="Последние задания", font=("Segoe UI", 15, "bold"), fg=TEXT_DARK, bg=BG_WHITE, anchor="w").pack(fill="x", pady=(0, 12))

        for att in history:
            row = tk.Frame(self._history_panel, bg=BG_WHITE)
            row.pack(fill="x", pady=6)

            left_txt = f"Попытка #{att.id} (тема/задание н/д*) · Ответ: {att.givenAnswer}"
            tk.Label(row, text=left_txt, font=("Segoe UI", 10), fg=TEXT_DARK, bg=BG_WHITE, anchor="w").pack(side="left", fill="x", expand=True)

            status_txt = "Верно" if att.isCorrect else "Неверно"
            status_col = GREEN if att.isCorrect else RED
            tk.Label(row, text=status_txt, font=("Segoe UI", 10, "bold"), fg=status_col, bg=BG_WHITE).pack(side="right")

            tk.Frame(self._history_panel, bg="#EFECE6", height=1).pack(fill="x")

        tk.Label(
            self._history_panel,
            text="* Ошибка модели: в Attempt отсутствуют ссылки на Direction и Task.",
            font=("Segoe UI", 9, "italic"),
            fg=TEXT_MUTED,
            bg=BG_WHITE,
            wraplength=340,
            justify="left",
        ).pack(anchor="w", pady=(10, 0))

    def onChildSelected(self, child: ChildProfile) -> None:
        self._selected_child = child
        self.showProfiles(self._children)
        self.showProgress(self.progressService.getProgress(child))
        self.showHistory(self.progressService.getAttemptHistory(child))

    def _exit_parent_mode(self) -> None:
        if self._on_exit_parent_mode is not None:
            self._on_exit_parent_mode()
