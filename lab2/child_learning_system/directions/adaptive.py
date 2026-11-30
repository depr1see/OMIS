"""Направление 1. Адаптивное обучение (Направление1.pdf)."""
from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional

from app import App
from models import Attempt, ChildProfile, Direction, Progress
from services import ITaskSelector
from storage import Storage
from tasks import Task


@dataclass
class AdaptiveSettings:
    """<<data>> Настройки адаптивного подбора сложности."""
    successThreshold: float
    failureThreshold: float
    attemptsWindow: int
    levelStep: int


class DifficultyAnalyzer:
    """Анализатор уровня сложности на основе прогресса и попыток."""

    def __init__(self, settings: AdaptiveSettings) -> None:
        self.settings: AdaptiveSettings = settings

    def calculateLevel(self, progress: Progress, attempts: List[Attempt]) -> int:
        recent = attempts[-self.settings.attemptsWindow :]
        if not recent:
            return 1
        rate = sum(1 for a in recent if a.isCorrect) / len(recent)
        if rate >= self.settings.successThreshold:
            return 1 + self.settings.levelStep
        return 1

    def needsReinforcement(self, progress: Progress) -> bool:
        if progress.completedCount == 0:
            return False
        fail_rate = progress.incorrectCount / progress.completedCount
        return fail_rate >= self.settings.failureThreshold


class AdaptiveTaskSelector(ITaskSelector):
    """Адаптивная стратегия выбора заданий.

    [ОШИБКА МОДЕЛИ]: Метод selectReinforcementTask не объявлен в ITaskSelector,
    поэтому LearningService не может его вызывать без изменения базового класса.
    """

    def __init__(self, storage: Storage, analyzer: DifficultyAnalyzer) -> None:
        self.storage: Storage = storage
        self.analyzer: DifficultyAnalyzer = analyzer

    def selectTask(self, child: ChildProfile, direction: Direction) -> Optional[Task]:
        tasks = self.storage.findTasks(child, direction)
        return tasks[0] if tasks else None

    def selectReinforcementTask(self, child: ChildProfile, direction: Direction) -> Optional[Task]:
        tasks = self.storage.findTasks(child, direction)
        return sorted(tasks, key=lambda t: t.difficulty)[0] if tasks else None


class AdaptiveApp(App):
    """<<main, injector>> Приложение с адаптивным обучением."""

    def createAdaptiveSettings(self) -> AdaptiveSettings:
        return AdaptiveSettings(
            successThreshold=0.8,
            failureThreshold=0.4,
            attemptsWindow=5,
            levelStep=1,
        )

    def createDifficultyAnalyzer(self) -> DifficultyAnalyzer:
        return DifficultyAnalyzer(self.createAdaptiveSettings())

    def createTaskSelector(self) -> ITaskSelector:
        return AdaptiveTaskSelector(self.createStorage(), self.createDifficultyAnalyzer())

    def main(self) -> None:
        super().main()
