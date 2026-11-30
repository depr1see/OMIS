"""Направление 3. Расширение контроля и аналитики для родителей (Направление3.pdf)."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import List

from app import App
from models import ChildProfile, Direction, Progress
from storage import Storage
from ui import ParentWindow


@dataclass
class StudySessionSummary:
    """<<data>> Сводка учебного занятия.

    [ОШИБКА МОДЕЛИ]: Поле durationMinutes невозможно вычислить из Attempt,
    так как Attempt хранит только dateTime, но не длительность выполнения.
    """
    date: datetime
    durationMinutes: int
    completedTasks: int
    correctAnswers: int
    child: ChildProfile


@dataclass
class DirectionStatistics:
    """<<data>> Статистика по направлению."""
    successRate: float
    averageScore: float
    completedTasks: int
    trend: str
    direction: Direction


@dataclass
class Recommendation:
    """<<data>> Рекомендация для родителей."""
    text: str
    priority: int
    direction: Direction


class RecommendationEngine:
    """Генератор рекомендаций по статистике направлений."""

    def buildRecommendations(self, stats: List[DirectionStatistics]) -> List[Recommendation]:
        recs: List[Recommendation] = []
        for s in stats:
            if s.successRate < 0.7:
                recs.append(
                    Recommendation(
                        text=f"Рекомендуется повторить тему «{s.direction.name}»",
                        priority=1,
                        direction=s.direction,
                    )
                )
        return recs


class AnalyticsService:
    """Сервис расширенной аналитики для родителей."""

    def __init__(self, storage: Storage, recommendationEngine: RecommendationEngine) -> None:
        self.storage: Storage = storage
        self.recommendationEngine: RecommendationEngine = recommendationEngine

    def getDirectionStatistics(self, child: ChildProfile, period: str) -> List[DirectionStatistics]:
        stats: List[DirectionStatistics] = []
        for p in self.storage.findProgress(child):
            rate = (p.correctCount / p.completedCount) if p.completedCount else 0.0
            avg = (p.totalScore / p.completedCount) if p.completedCount else 0.0
            stats.append(
                DirectionStatistics(
                    successRate=rate,
                    averageScore=avg,
                    completedTasks=p.completedCount,
                    trend="stable",
                    direction=p.direction,
                )
            )
        return stats

    def getStudyHistory(self, child: ChildProfile, period: str) -> List[StudySessionSummary]:
        attempts = self.storage.findAttempts(child)
        if not attempts:
            return []
        return [
            StudySessionSummary(
                date=attempts[-1].dateTime,
                durationMinutes=0,
                completedTasks=len(attempts),
                correctAnswers=sum(1 for a in attempts if a.isCorrect),
                child=child,
            )
        ]

    def getRecommendations(self, child: ChildProfile) -> List[Recommendation]:
        stats = self.getDirectionStatistics(child, "all")
        return self.recommendationEngine.buildRecommendations(stats)


class ParentAnalyticsWindow(ParentWindow):
    """<<UI>> Расширенное окно родителя с аналитикой и рекомендациями."""

    def __init__(self, *args, analyticsService: AnalyticsService, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.analyticsService: AnalyticsService = analyticsService

    def showProgress(self, progress: List[Progress]) -> None:
        super().showProgress(progress)

    def showStatistics(self, stats: List[DirectionStatistics]) -> None:
        pass

    def showStudyHistory(self, history: List[StudySessionSummary]) -> None:
        pass

    def showRecommendations(self, items: List[Recommendation]) -> None:
        pass

    def onPeriodSelected(self, period: str) -> None:
        pass

    def onDirectionFilterSelected(self, direction: Direction) -> None:
        pass


class AnalyticsApp(App):
    """<<main, injector>> Приложение с аналитикой для родителей."""

    def createRecommendationEngine(self) -> RecommendationEngine:
        return RecommendationEngine()

    def createAnalyticsService(self) -> AnalyticsService:
        return AnalyticsService(self.createStorage(), self.createRecommendationEngine())

    def createParentWindow(self) -> ParentWindow:
        assert self._root is not None
        if self._parent_window is None:
            self._parent_window = ParentAnalyticsWindow(
                root=self._root,
                progressService=self.createProgressService(),
                on_exit_parent_mode=self._switch_to_child,
                analyticsService=self.createAnalyticsService(),
            )
        return self._parent_window

    def main(self) -> None:
        super().main()
