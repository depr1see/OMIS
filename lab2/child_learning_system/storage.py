"""Хранилище данных Storage строго по базовой диаграмме классов.

Методы на базовой диаграмме:
+ findChildren(): List<ChildProfile>
+ findDirections(child: ChildProfile): List<Direction>
+ findTasks(child: ChildProfile, direction: Direction): List<Task>
+ saveAttempt(attempt: Attempt): void
+ saveProgress(progress: Progress): void
+ findProgress(child: ChildProfile): List<Progress>
+ findAttempts(child: ChildProfile): List<Attempt>

[ОШИБКИ МОДЕЛИ В STORAGE]:
1. Отсутствует метод saveChild(child: ChildProfile) — невозможно сохранить новый профиль из окна 7.
2. saveAttempt(attempt) не принимает ChildProfile, а Attempt не хранит ссылку на ребёнка.
3. saveProgress(progress) не принимает ChildProfile, а Progress не хранит ссылку на ребёнка.
"""
from __future__ import annotations

from datetime import datetime
from typing import List

from models import Attempt, ChildProfile, Direction, Progress
from tasks import ChoiceTask, LogicTask, Task


class Storage:
    """Хранилище профилей, направлений, заданий, прогресса и попыток."""

    def __init__(self) -> None:
        self._directions: List[Direction] = [
            Direction(id=1, name="Математика"),
            Direction(id=2, name="Чтение"),
            Direction(id=3, name="Логика"),
            Direction(id=4, name="Окружающий мир"),
            Direction(id=5, name="Развитие памяти"),
        ]

        d_math, d_read, d_logic, d_world, d_mem = self._directions

        # Начальные данные строго соответствуют макетам окон (Аня 6 лет, Миша 8 лет)
        anya_progress = [
            Progress(completedCount=6, correctCount=5, incorrectCount=1, totalScore=40, direction=d_math),
            Progress(completedCount=3, correctCount=2, incorrectCount=1, totalScore=20, direction=d_read),
            Progress(completedCount=8, correctCount=7, incorrectCount=1, totalScore=50, direction=d_logic),
            Progress(completedCount=2, correctCount=1, incorrectCount=1, totalScore=10, direction=d_world),
            Progress(completedCount=0, correctCount=0, incorrectCount=0, totalScore=0, direction=d_mem),
        ]
        anya_attempts = [
            Attempt(id=1, dateTime=datetime(2026, 11, 20, 10, 15), givenAnswer="5", isCorrect=True, score=10),
            Attempt(id=2, dateTime=datetime(2026, 11, 20, 10, 20), givenAnswer="Яблоко", isCorrect=True, score=10),
            Attempt(id=3, dateTime=datetime(2026, 11, 20, 10, 25), givenAnswer="Лето", isCorrect=False, score=0),
            Attempt(id=4, dateTime=datetime(2026, 11, 20, 10, 30), givenAnswer="А", isCorrect=True, score=10),
        ]

        misha_progress = [
            Progress(completedCount=8, correctCount=7, incorrectCount=1, totalScore=70, direction=d_math),
            Progress(completedCount=5, correctCount=4, incorrectCount=1, totalScore=40, direction=d_read),
            Progress(completedCount=6, correctCount=5, incorrectCount=1, totalScore=50, direction=d_logic),
            Progress(completedCount=4, correctCount=3, incorrectCount=1, totalScore=30, direction=d_world),
            Progress(completedCount=2, correctCount=2, incorrectCount=0, totalScore=20, direction=d_mem),
        ]
        misha_attempts = [
            Attempt(id=5, dateTime=datetime(2026, 11, 20, 11, 0), givenAnswer="9", isCorrect=True, score=10),
            Attempt(id=6, dateTime=datetime(2026, 11, 20, 11, 10), givenAnswer="2, 4, 6", isCorrect=True, score=10),
        ]

        self._children: List[ChildProfile] = [
            ChildProfile(id=1, name="Аня", age=6, level=2, progress=anya_progress, attempts=anya_attempts),
            ChildProfile(id=2, name="Миша", age=8, level=2, progress=misha_progress, attempts=misha_attempts),
        ]

        self._tasks: List[Task] = [
            ChoiceTask(
                id=1,
                title="Сколько яблок?",
                question="Сколько яблок на картинке?",
                difficulty=2,
                minAge=4,
                maxAge=10,
                direction=d_math,
                options=["3", "4", "5", "6"],
                correctOption="5",
            ),
            ChoiceTask(
                id=2,
                title="Сложение чисел",
                question="Сколько будет 4 + 3?",
                difficulty=2,
                minAge=5,
                maxAge=10,
                direction=d_math,
                options=["6", "7", "8", "9"],
                correctOption="7",
            ),
            ChoiceTask(
                id=3,
                title="Первая буква",
                question="С какой буквы начинается слово «Арбуз»?",
                difficulty=1,
                minAge=4,
                maxAge=10,
                direction=d_read,
                options=["А", "О", "У", "Б"],
                correctOption="А",
            ),
            ChoiceTask(
                id=4,
                title="Найди лишнее",
                question="Что лишнее: стул, стол, шкаф, яблоко?",
                difficulty=2,
                minAge=5,
                maxAge=10,
                direction=d_logic,
                options=["Стул", "Стол", "Шкаф", "Яблоко"],
                correctOption="Яблоко",
            ),
            LogicTask(
                id=5,
                title="Продолжи ряд",
                question="Введи числа по возрастанию через запятую (из 6, 2, 4):",
                difficulty=2,
                minAge=6,
                maxAge=10,
                direction=d_logic,
                correctSequence=["2", "4", "6"],
            ),
            ChoiceTask(
                id=6,
                title="Времена года",
                question="Какое время года наступает после зимы?",
                difficulty=1,
                minAge=4,
                maxAge=10,
                direction=d_world,
                options=["Весна", "Лето", "Осень", "Зима"],
                correctOption="Весна",
            ),
            ChoiceTask(
                id=7,
                title="Запомни цвет",
                question="Какого цвета светофор разрешает переходить дорогу?",
                difficulty=1,
                minAge=4,
                maxAge=10,
                direction=d_mem,
                options=["Красный", "Жёлтый", "Зелёный", "Синий"],
                correctOption="Зелёный",
            ),
        ]

        self._orphan_attempts: List[Attempt] = []
        self._orphan_progress: List[Progress] = []

    def findChildren(self) -> List[ChildProfile]:
        return list(self._children)

    def findDirections(self, child: ChildProfile) -> List[Direction]:
        return list(self._directions)

    def findTasks(self, child: ChildProfile, direction: Direction) -> List[Task]:
        return [
            t
            for t in self._tasks
            if t.direction.id == direction.id and t.minAge <= child.age <= t.maxAge
        ]

    def saveAttempt(self, attempt: Attempt) -> None:
        """[ОШИБКА МОДЕЛИ]: Сигнатура saveAttempt(attempt: Attempt) не принимает ChildProfile,
        а класс Attempt не хранит ссылку на ребёнка. Невозможно определить, к какому
        ChildProfile привязать новую попытку, поэтому она не попадает в child.attempts.
        """
        print(
            "[ОШИБКА МОДЕЛИ -> Storage.saveAttempt] Невозможно привязать Attempt(id="
            f"{attempt.id}) к ChildProfile: параметр child отсутствует в сигнатуре, "
            "а в Attempt нет поля childId."
        )
        self._orphan_attempts.append(attempt)

    def saveProgress(self, progress: Progress) -> None:
        """[ОШИБКА МОДЕЛИ]: Сигнатура saveProgress(progress: Progress) не принимает ChildProfile,
        а класс Progress не хранит ссылку на ребёнка.
        """
        print(
            "[ОШИБКА МОДЕЛИ -> Storage.saveProgress] Невозможно определить владельца "
            f"Progress(direction={progress.direction.name}): параметр child отсутствует."
        )
        self._orphan_progress.append(progress)

    def findProgress(self, child: ChildProfile) -> List[Progress]:
        return list(child.progress)

    def findAttempts(self, child: ChildProfile) -> List[Attempt]:
        return list(child.attempts)
