"""Сервисы бизнес-логики строго по базовой диаграмме классов."""
from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Dict, List, Optional

from models import Attempt, ChildProfile, Direction, Progress
from storage import Storage
from tasks import Task


class ITaskSelector(ABC):
    """<<interface>> Интерфейс стратегии подбора задания."""

    @abstractmethod
    def selectTask(self, child: ChildProfile, direction: Direction) -> Optional[Task]:
        raise NotImplementedError


class AgeLevelTaskSelector(ITaskSelector):
    """Подбор задания по возрасту и уровню ребёнка."""

    def __init__(self, storage: Storage) -> None:
        self.storage: Storage = storage
        self._cursor: Dict[tuple, int] = {}

    def selectTask(self, child: ChildProfile, direction: Direction) -> Optional[Task]:
        tasks = self.storage.findTasks(child, direction)
        if not tasks:
            return None
        sorted_tasks = sorted(tasks, key=lambda t: abs(t.difficulty - child.level))
        key = (child.id, direction.id)
        idx = self._cursor.get(key, 0)
        task = sorted_tasks[idx % len(sorted_tasks)]
        self._cursor[key] = idx + 1
        return task


class LearningService:
    """Подсистема обучения (профили, направления, выдача следующего задания)."""

    def __init__(self, taskSelector: ITaskSelector, storage: Storage) -> None:
        self.taskSelector: ITaskSelector = taskSelector
        self.storage: Storage = storage

    def getChildProfiles(self) -> List[ChildProfile]:
        return self.storage.findChildren()

    def getAvailableDirections(self, child: ChildProfile) -> List[Direction]:
        return self.storage.findDirections(child)

    def getNextTask(self, child: ChildProfile, direction: Direction) -> Optional[Task]:
        return self.taskSelector.selectTask(child, direction)


class ResultService:
    """Подсистема учёта результатов."""

    def __init__(self, storage: Storage) -> None:
        self.storage: Storage = storage
        self._attempt_seq: int = 100

    def processAnswer(self, child: ChildProfile, task: Task, answer: str) -> Attempt:
        is_correct = task.checkAnswer(answer)
        score = 10 if is_correct else 0
        self._attempt_seq += 1
        attempt = Attempt(
            id=self._attempt_seq,
            dateTime=datetime.now(),
            givenAnswer=answer,
            isCorrect=is_correct,
            score=score,
        )
        self.storage.saveAttempt(attempt)
        self.updateProgress(child, attempt)
        return attempt

    def updateProgress(self, child: ChildProfile, attempt: Attempt) -> None:
        """[ОШИБКА МОДЕЛИ]: Метод updateProgress(child, attempt) не получает Direction
        или Task, а класс Attempt не содержит ссылки на Task/Direction.
        Следовательно, сервис не может определить, для какого именно направления
        нужно обновить объект Progress.
        """
        print(
            "[ОШИБКА МОДЕЛИ -> ResultService.updateProgress] Невозможно обновить Progress "
            f"для ребёнка {child.name}: объект Attempt(id={attempt.id}) не содержит ссылки "
            "на Task или Direction."
        )


class ExerciseService:
    """Подсистема интерактивных упражнений."""

    def __init__(self, resultService: ResultService) -> None:
        self.resultService: ResultService = resultService

    def submitAnswer(self, child: ChildProfile, task: Task, answer: str) -> Attempt:
        return self.resultService.processAnswer(child, task, answer)


class ProgressService:
    """Подсистема просмотра прогресса (для родителя)."""

    def __init__(self, storage: Storage) -> None:
        self.storage: Storage = storage

    def getChildProfiles(self) -> List[ChildProfile]:
        return self.storage.findChildren()

    def getProgress(self, child: ChildProfile) -> List[Progress]:
        return self.storage.findProgress(child)

    def getAttemptHistory(self, child: ChildProfile) -> List[Attempt]:
        return self.storage.findAttempts(child)
