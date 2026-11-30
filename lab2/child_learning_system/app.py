"""Точка входа и DI-контейнер App (<<main, injector>>) по базовой диаграмме классов."""
from __future__ import annotations

import tkinter as tk
from typing import Optional

from services import (
    AgeLevelTaskSelector,
    ExerciseService,
    ITaskSelector,
    LearningService,
    ProgressService,
    ResultService,
)
from storage import Storage
from ui import ChildWindow, ParentWindow


class App:
    """<<main, injector>> Сборка зависимостей и запуск приложения.

    Методы из базовой диаграммы классов:
    + main(): void
    + createChildWindow(): ChildWindow
    + createParentWindow(): ParentWindow
    + createLearningService(): LearningService
    + createExerciseService(): ExerciseService
    + createResultService(): ResultService
    + createProgressService(): ProgressService
    + createTaskSelector(): ITaskSelector
    + createStorage(): Storage
    """

    def __init__(self) -> None:
        self._root: Optional[tk.Tk] = None
        self._storage: Optional[Storage] = None
        self._task_selector: Optional[ITaskSelector] = None
        self._result_service: Optional[ResultService] = None
        self._learning_service: Optional[LearningService] = None
        self._exercise_service: Optional[ExerciseService] = None
        self._progress_service: Optional[ProgressService] = None
        self._child_window: Optional[ChildWindow] = None
        self._parent_window: Optional[ParentWindow] = None

    def createStorage(self) -> Storage:
        if self._storage is None:
            self._storage = Storage()
        return self._storage

    def createTaskSelector(self) -> ITaskSelector:
        if self._task_selector is None:
            self._task_selector = AgeLevelTaskSelector(self.createStorage())
        return self._task_selector

    def createResultService(self) -> ResultService:
        if self._result_service is None:
            self._result_service = ResultService(self.createStorage())
        return self._result_service

    def createLearningService(self) -> LearningService:
        if self._learning_service is None:
            self._learning_service = LearningService(
                taskSelector=self.createTaskSelector(),
                storage=self.createStorage(),
            )
        return self._learning_service

    def createExerciseService(self) -> ExerciseService:
        if self._exercise_service is None:
            self._exercise_service = ExerciseService(
                resultService=self.createResultService(),
            )
        return self._exercise_service

    def createProgressService(self) -> ProgressService:
        if self._progress_service is None:
            self._progress_service = ProgressService(
                storage=self.createStorage(),
            )
        return self._progress_service

    def createChildWindow(self) -> ChildWindow:
        assert self._root is not None
        if self._child_window is None:
            self._child_window = ChildWindow(
                root=self._root,
                learningService=self.createLearningService(),
                exerciseService=self.createExerciseService(),
                on_open_parent_mode=self._switch_to_parent,
            )
        return self._child_window

    def createParentWindow(self) -> ParentWindow:
        assert self._root is not None
        if self._parent_window is None:
            self._parent_window = ParentWindow(
                root=self._root,
                progressService=self.createProgressService(),
                on_exit_parent_mode=self._switch_to_child,
            )
        return self._parent_window

    def _switch_to_parent(self) -> None:
        if self._child_window is not None:
            self._child_window.unmount()
        self.createParentWindow().mount()

    def _switch_to_child(self) -> None:
        if self._parent_window is not None:
            self._parent_window.unmount()
        self.createChildWindow().mount()

    def main(self) -> None:
        self._root = tk.Tk()
        self._root.title("Обучающая система")
        self._root.geometry("940x620")
        self._root.minsize(860, 560)

        self.createParentWindow()
        self.createChildWindow().mount()
        self._root.mainloop()
