# ДЗ 6. Статический анализ и CI

В проекте исправлены замечания статических анализаторов, выполнен рефакторинг кода Python-клиента банковского сервиса и настроены автоматические проверки в GitHub Actions. Дополнительно проведён анализ тестового кода.

## Установка зависимостей

Для запуска нужны Python 3.12 и JDK 21 (Java используется в системных тестах).

В корне проекта выполните команды в PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

## Запуск проверок

**Основные проверки:**

```powershell
.\.venv\Scripts\python.exe scripts/run_checks.py
```

Скрипт `run_checks.py` последовательно запускает Black, Flake8, проверку когнитивной сложности (порог 7), Pyrefly, Vulture, Bandit и pytest. Вывод и коды завершения всех проверок сохраняются в `reports/static-analysis.md`. Если хотя бы одна проверка не пройдена, скрипт завершается с ненулевым кодом.

**Дополнительный анализ:**

```powershell
.\.venv\Scripts\python.exe scripts/collect_extended_analysis.py
```

Скрипт `collect_extended_analysis.py` сравнивает результаты анализа исходного и исправленного кода, запускает Vulture и Bandit для тестов до и после очистки и повторяет основные проверки. Исходные файлы анализируются во временном каталоге без изменения рабочего проекта. Результаты сохраняются в `reports/extended-analysis.md`, а изменения кода — в `reports/source-changes.diff`. Замечания дополнительных проверок тестов сохраняются для разбора в аналитическом отчёте.

**Отдельный запуск тестов и автоформатирование:**

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m black src
```

## GitHub Actions

[Workflow](.github/workflows/static-analysis.yml) запускается при `push` и `pull_request`. Он устанавливает зависимости, выполняет основные проверки и публикует отчёт в разделе Summary и в артефакте `static-analysis-report`.

[Результаты запусков GitHub Actions](https://github.com/LiDa06/LishmanovaDD_HW6/actions).

## Отчёты

- [Аналитический отчёт](reports/analysis.md) - описание обнаруженных ошибок, исправлений и настроек анализаторов.
- [Дополнительный анализ](reports/extended-analysis.md) - результаты проверок до и после исправлений, анализ тестов.
- [Фактический отчёт CI](reports/static-analysis-ci.md) - результаты проверок в GitHub Actions.

При локальном запуске проверок автоматически формируется файл `reports/static-analysis.md`.