# Домашнее задание 6 — статический анализ и CI

Python-клиент банковского сервиса. Исходные зависимости и серверные JAR сохранены. Цель — базовый уровень на 6 баллов; цепочка из всех шести проверок обязательна по общим требованиям, поэтому выполнены также минимальные исправления типизации и когнитивной сложности.

## 1. Окружение (Windows PowerShell)

Установите Python 3.12 и JDK 21. В корне проекта выполните:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
java -version
.\.venv\Scripts\python.exe -m black src
.\.venv\Scripts\python.exe scripts/run_checks.py
```

Black запускается локально как форматтер один раз, в CI — только в режиме `--check --diff`. Локальный запуск создаёт `reports/static-analysis.md` и завершается ненулевым кодом, если хотя бы одна проверка не прошла. Использование полного пути к Python не требует изменения политики PowerShell.

В Linux/macOS: `python3.12 -m venv .venv`, затем `.venv/bin/python -m pip install -r requirements-dev.txt`, `.venv/bin/python -m black src`, `.venv/bin/python scripts/run_checks.py`.

## 2. Порядок проверок

1. `black --check --diff src`
2. `flake8 src --extend-ignore=CCR001`
3. `flake8 src --max-cognitive-complexity=7 --select=CCR001`
4. `pyrefly check` (исходный `pyrefly.toml`)
5. `vulture src vulture_whitelist.py`
6. `bandit -r src`
7. `pytest -q`

Все проверки запускаются последовательно, даже при обнаружении ошибок, чтобы получить полный отчёт. После последней проверки скрипт возвращает код 1, если хотя бы один инструмент завершился ошибкой. Никаких `|| true` или `continue-on-error: true` нет.

Дополнительный анализ тестов Vulture:

```powershell
.\.venv\Scripts\python.exe -m vulture tests > reports/vulture-tests.txt
```

Ненулевой код при обнаружении кандидатов ожидаем; разберите реальный вывод в аналитическом отчёте. Не запускайте whitelist как Python-скрипт: это входной файл для Vulture.

## 3. GitHub

Создайте пустой **публичный** репозиторий `homework-6-static-analysis` на GitHub (без README, .gitignore и лицензии). Замените строку в `GitHubURL.txt` на настоящий URL своего репозитория. Из корня проекта:

```powershell
git init
git branch -M main
git add .
git commit -m "feat: fix static analysis findings and configure CI"
git remote add origin https://github.com/YOUR_USERNAME/homework-6-static-analysis.git
git push -u origin main
```

Замените YOUR_USERNAME на свой логин. Если GitHub требует вход, авторизуйтесь через браузер/Git Credential Manager. Не публикуйте токены.

Откройте Actions → Static analysis and tests → последний запуск. Проверьте зелёный статус всех проверок и скачайте `static-analysis-report` из Artifacts. В Summary также будет Markdown-отчёт. При ошибке смотрите реальный вывод, исправляйте её, повторяйте проверки и пушьте новый коммит. Не сдавайте архив до успешного запуска.

## 4. Сдача

- ZIP проекта без `.git`, `.venv`, `__pycache__` и временных БД; обязательно оставьте `.github`, `server`, `src`, `tests`, конфигурации и заполненный `GitHubURL.txt`.
- `reports/analysis.md` — аналитическая часть; дополнить результатом Vulture для tests и реальными результатами после локального/CI-прогона.
- `static-analysis.md` из GitHub Actions — фактическая часть.

## 5. Статус подготовки

В среде подготовки недоступен PyPI: не установились шесть анализаторов и `javaobj-py3`. Проверен синтаксис и выполнены 70 тестов без Java-сервера. Полный прогон до последней корректировки показал 69 passed / 2 failed: Java-сервер запускался, но отсутствовала библиотека Java-десериализации. Дополнительно выявлена ошибка проверки идентификатора сессии 0, устранена в коде и тестах. Полный успешный прогон в окружении с зависимостями ещё необходим. Версии анализаторов в `requirements-dev.txt` выбраны для воспроизводимости; фактическую совместимость подтвердите локально/в CI.
