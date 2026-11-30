"""Направление 2. Расширение интерактивных возможностей (Направление2.pdf)."""
from __future__ import annotations

from dataclasses import dataclass
from typing import List

from app import App
from models import Attempt, ChildProfile, Direction
from storage import Storage
from tasks import Task
from ui import ChildWindow


@dataclass
class Animation:
    """<<data>> Анимация игрового события."""
    name: str
    durationMs: int


class AnimationPlayer:
    """Проигрыватель анимаций."""

    def play(self, animation: Animation) -> None:
        pass

    def stop(self) -> None:
        pass


class MemoryGameTask(Task):
    """Игровое задание на запоминание пар карточек."""

    def __init__(
        self,
        id: int,
        title: str,
        question: str,
        difficulty: int,
        minAge: int,
        maxAge: int,
        direction: Direction,
        pairs: List[str],
        timeLimitSec: int,
    ) -> None:
        super().__init__(id, title, question, difficulty, minAge, maxAge, direction)
        self.pairs: List[str] = pairs
        self.timeLimitSec: int = timeLimitSec

    def checkAnswer(self, answer: str) -> bool:
        return answer.strip() != ""


class DragDropTask(Task):
    """Интерактивное задание с перетаскиванием элементов."""

    def __init__(
        self,
        id: int,
        title: str,
        question: str,
        difficulty: int,
        minAge: int,
        maxAge: int,
        direction: Direction,
        items: List[str],
        targets: List[str],
    ) -> None:
        super().__init__(id, title, question, difficulty, minAge, maxAge, direction)
        self.items: List[str] = items
        self.targets: List[str] = targets

    def checkAnswer(self, answer: str) -> bool:
        return answer.strip() != ""


class InteractiveStorage(Storage):
    """Хранилище с поддержкой интерактивных игровых заданий."""

    def findTasks(self, child: ChildProfile, direction: Direction) -> List[Task]:
        return super().findTasks(child, direction)


class GameWindow(ChildWindow):
    """<<UI>> Расширенное окно с игровыми обработчиками и анимациями."""

    def __init__(self, *args, animationPlayer: AnimationPlayer, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.animationPlayer: AnimationPlayer = animationPlayer

    def showTask(self, task: Task) -> None:
        super().showTask(task)

    def showResult(self, attempt: Attempt) -> None:
        super().showResult(attempt)

    def onCardFlipped(self, index: int) -> None:
        pass

    def onItemDropped(self, item: str, target: str) -> None:
        pass


class InteractiveApp(App):
    """<<main, injector>> Приложение с интерактивными играми."""

    def createStorage(self) -> Storage:
        if self._storage is None:
            self._storage = InteractiveStorage()
        return self._storage

    def createAnimationPlayer(self) -> AnimationPlayer:
        return AnimationPlayer()

    def createChildWindow(self) -> ChildWindow:
        assert self._root is not None
        if self._child_window is None:
            self._child_window = GameWindow(
                root=self._root,
                learningService=self.createLearningService(),
                exerciseService=self.createExerciseService(),
                on_open_parent_mode=self._switch_to_parent,
                animationPlayer=self.createAnimationPlayer(),
            )
        return self._child_window
