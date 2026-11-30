"""Классы данных (<<data>>) строго по базовой диаграмме классов.

Согласно п. 7.17 Приложения 3, классы со стереотипом <<data>> не содержат методов.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import List


@dataclass
class Direction:
    """<<data>> Образовательное направление (тема)."""
    id: int
    name: str


@dataclass
class Progress:
    """<<data>> Прогресс по конкретному направлению.

    Связь на диаграмме: Progress (*) ---> (1) Direction.
    [ОШИБКА МОДЕЛИ]: Отсутствует ссылка на ChildProfile (композиция однонаправленная
    от ChildProfile к Progress), из-за чего Storage.saveProgress(progress) не знает,
    какому ребёнку принадлежит запись.
    """
    completedCount: int
    correctCount: int
    incorrectCount: int
    totalScore: int
    direction: Direction


@dataclass
class Attempt:
    """<<data>> Попытка выполнения задания.

    [ОШИБКА МОДЕЛИ]: Отсутствуют ссылки на Task, Direction и ChildProfile.
    Следствия при строгой реализации:
    1) ResultService.updateProgress(child, attempt) не может определить Direction;
    2) Storage.saveAttempt(attempt) не знает, к какому ребёнку привязать попытку;
    3) ChildWindow.showResult(attempt) не может показать правильный ответ задания;
    4) ParentWindow.showHistory(history) не может вывести название темы и задания.
    """
    id: int
    dateTime: datetime
    givenAnswer: str
    isCorrect: bool
    score: int


@dataclass
class ChildProfile:
    """<<data>> Профиль ребёнка.

    Связи на диаграмме:
    - ChildProfile (1) <◆--- (0..*) Progress
    - ChildProfile (1) ---> (*) Attempt
    [ОШИБКА МОДЕЛИ]: Отсутствует атрибут color (цвет профиля), хотя в макете
    окна 7 («Добавление профиля») присутствует выбор цвета профиля из 5 вариантов.
    """
    id: int
    name: str
    age: int
    level: int
    progress: List[Progress] = field(default_factory=list)
    attempts: List[Attempt] = field(default_factory=list)
