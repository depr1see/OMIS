# Интерактивная система для детского обучения и развития (ЛР №2 по ОМИС)

Реализация объектной модели строго по выданным диаграммам и макетам (язык: Python 3, GUI: Tkinter).

## Запуск программы

Дополнительные библиотеки не требуются (используется стандартная библиотека Python `tkinter`).

```bash
py main.py
```

## Структура проекта

- `main.py` — запуск приложения (`App().main()`).
- `app.py` — класс `App` (`<<main, injector>>`), фабричные методы и внедрение зависимостей.
- `models.py` — классы данных `<<data>>`: `ChildProfile`, `Direction`, `Progress`, `Attempt`.
- `tasks.py` — иерархия заданий: `Task` (`<<abstract>>`), `ChoiceTask`, `LogicTask`.
- `storage.py` — класс `Storage` с методами базовой диаграммы классов.
- `services.py` — `ITaskSelector`, `AgeLevelTaskSelector`, `LearningService`, `ExerciseService`, `ResultService`, `ProgressService`.
- `ui.py` — классы `ChildWindow` и `ParentWindow` (`<<UI>>`), реализующие все 7 окон из макетов и диаграммы состояний UI.
- `directions/` — классы трёх направлений развития (`adaptive.py`, `interactive.py`, `analytics.py`).

## Поведение при строгом следовании модели

В коде специально **не добавлялись** отсутствующие на базовой диаграмме классов поля и методы моделей/хранилища, поэтому дефекты объектной модели воспроизводятся явно:
1. В окне 7 («Добавление профиля») сохранение профиля невозможно — в `Storage` нет `saveChild()`, а в `ChildProfile` нет поля `color`.
2. В `ResultService.updateProgress(child, attempt)` невозможно обновить прогресс нужного направления, так как `Attempt` не содержит ссылки на `Task` или `Direction`.
3. В `Storage.saveAttempt(attempt)` и `Storage.saveProgress(progress)` не передаётся `ChildProfile`, поэтому новые попытки не привязываются к ребёнку.
4. В окне 2 («Выбор направления») недоступны баллы и прогресс по темам — `ChildWindow` не связан с `ProgressService` или `Storage`.
5. В окне 5 («Результат: неверно») и окне 6 («Последние задания») недоступны название темы, текст задания и правильный ответ — `Attempt` не хранит ссылку на `Task`.

Ссылка на материалы: https://drive.google.com/drive/folders/1khpFpsy6twFPRAXniW_LLrJsPb67fTSa
