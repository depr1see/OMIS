"""Иерархия заданий строго по базовой диаграмме классов."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List

from models import Direction


class Task(ABC):
    """<<abstract>> Базовый класс образовательного задания.

    Связь на диаграмме: Task (*) ---> (1) Direction.
    [ОШИБКА МОДЕЛИ]: Отсутствует поле для изображения/иллюстрации, хотя в макете
    окна 3 («Окно задания») отображается картинка с 5 яблоками.
    """

    def __init__(
        self,
        id: int,
        title: str,
        question: str,
        difficulty: int,
        minAge: int,
        maxAge: int,
        direction: Direction,
    ) -> None:
        self.id: int = id
        self.title: str = title
        self.question: str = question
        self.difficulty: int = difficulty
        self.minAge: int = minAge
        self.maxAge: int = maxAge
        self.direction: Direction = direction

    @abstractmethod
    def checkAnswer(self, answer: str) -> bool:
        """Проверить ответ ребёнка."""
        raise NotImplementedError


class ChoiceTask(Task):
    """Задание с выбором одного варианта ответа."""

    def __init__(
        self,
        id: int,
        title: str,
        question: str,
        difficulty: int,
        minAge: int,
        maxAge: int,
        direction: Direction,
        options: List[str],
        correctOption: str,
    ) -> None:
        super().__init__(id, title, question, difficulty, minAge, maxAge, direction)
        self.options: List[str] = options
        self.correctOption: str = correctOption

    def checkAnswer(self, answer: str) -> bool:
        return answer.strip().lower() == self.correctOption.strip().lower()


class LogicTask(Task):
    """Логическое задание на последовательность.

    [ОШИБКА МОДЕЛИ]: В макетах пользовательского интерфейса отсутствует экран
    для ввода/сборки последовательности (показан только макет для ChoiceTask).
    """

    def __init__(
        self,
        id: int,
        title: str,
        question: str,
        difficulty: int,
        minAge: int,
        maxAge: int,
        direction: Direction,
        correctSequence: List[str],
    ) -> None:
        super().__init__(id, title, question, difficulty, minAge, maxAge, direction)
        self.correctSequence: List[str] = correctSequence

    def checkAnswer(self, answer: str) -> bool:
        parts = [p.strip().lower() for p in answer.split(",") if p.strip()]
        expected = [p.strip().lower() for p in self.correctSequence]
        return parts == expected
