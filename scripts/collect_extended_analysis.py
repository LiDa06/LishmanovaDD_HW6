"""Collect reproducible evidence for the extended (10-point) homework report.

Run from the existing virtual environment. Original files are scanned only in
an isolated temporary directory. Findings are recorded, not suppressed.
"""

import difflib
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

from run_checks import CHECKS

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
REPORT = ROOT / "reports" / "extended-analysis.md"
DIFF = ROOT / "reports" / "source-changes.diff"
ENV = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")

TEST_CHECKS = [
    ("Vulture (tests)", ["-m", "vulture", "tests"]),
    ("Bandit (tests)", ["-m", "bandit", "-r", "tests"]),
]
ORIGINAL_CHECKS = [
    (name, args[:-1] if name == "Vulture" else args)
    for name, args in CHECKS
    if name != "Pytest"
]
PACKAGES = (
    "black", "flake8", "flake8-cognitive-complexity", "pyrefly", "vulture",
    "bandit", "pytest", "requests", "javaobj-py3",
)


def extract_reference(archive: Path, destination: Path) -> None:
    """Extract only source and known configuration files, never executable JARs."""
    with ZipFile(archive) as z:
        for member in z.infolist():
            path = PurePosixPath(member.filename)
            if member.is_dir():
                continue
            if path.is_absolute() or ".." in path.parts or "\\" in member.filename:
                raise ValueError(f"Unsafe archive member: {member.filename}")
            permitted = (
                path.parts[0] in ("src", "tests") and path.suffix == ".py"
                or member.filename in ("pyrefly.toml", "pytest.ini", "requirements.txt")
            )
            if not permitted:
                raise ValueError(f"Unexpected archive member: {member.filename}")
            target = destination.joinpath(*path.parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(z.read(member))


def append(text: str) -> None:
    with REPORT.open("a", encoding="utf-8") as out:
        out.write(text)


def execute(name: str, arguments: list[str], cwd: Path) -> tuple[int, str]:
    if arguments[0] == "pyrefly":
        executable = Path(sys.executable).with_name(
            "pyrefly.exe" if sys.platform == "win32" else "pyrefly"
        )
        command = [str(executable), *arguments[1:]]
        display = shlex.join(arguments)
    else:
        command = [sys.executable, *arguments]
        display = shlex.join(["python", *arguments])
    print(f"  {name}: {display}", flush=True)
    try:
        result = subprocess.run(
            command, cwd=cwd, env=ENV, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, encoding="utf-8", errors="replace",
            timeout=180, check=False,
        )
        code, output = result.returncode, result.stdout
    except subprocess.TimeoutExpired as exc:
        raw = exc.stdout or b""
        output = (raw.decode("utf-8", errors="replace") if isinstance(raw, bytes) else raw)
        code, output = 124, output + "\nCommand timed out after 180 seconds."
    except OSError as exc:
        code, output = 127, str(exc)
    # Normalize only the absolute checkout path; diagnostic text stays intact.
    output = output.replace(str(cwd), "<project>").replace(cwd.as_posix(), "<project>")
    print(f"    Exit code: {code}", flush=True)
    fence = "~" * max(4, max((len(x) + 1 for x in re.findall(r"~+", output)), default=4))
    append(f"\n### {name}\n\nCommand: `{display}`\n\nExit code: **{code}**\n\n"
           f"{fence}text\n{output.rstrip()}\n{fence}\n")
    return code, output


def section(title: str, checks: list, cwd: Path) -> dict:
    print(f"\n=== {title} ===", flush=True)
    append(f"\n## {title}\n")
    return {name: execute(name, args, cwd) for name, args in checks}


def bandit_counts(output: str) -> str:
    counts = Counter(re.findall(r"(?:>>\s*)?Issue:\s*\[(B\d+):[^\]]+\]", output))
    return ", ".join(f"{key}: {n}" for key, n in sorted(counts.items())) or "no issue lines"


def write_diff(original: Path) -> None:
    paths = set()
    for base in (original, ROOT):
        for folder in ("src", "tests"):
            paths.update(
                p.relative_to(base).as_posix() for p in (base / folder).rglob("*.py")
                if "__pycache__" not in p.parts
            )
    paths.update(("pyrefly.toml", "pytest.ini", "requirements.txt", "requirements-dev.txt",
                  ".flake8", ".gitignore", "vulture_whitelist.py",
                  ".github/workflows/static-analysis.yml", "scripts/run_checks.py"))
    with DIFF.open("w", encoding="utf-8", newline="\n") as out:
        for name in sorted(paths):
            a, b = original / name, ROOT / name
            before = a.read_text(encoding="utf-8").splitlines(keepends=True) if a.is_file() else []
            after = b.read_text(encoding="utf-8").splitlines(keepends=True) if b.is_file() else []
            # Normalize line endings and missing terminal newlines for readable diffs.
            before = [line.rstrip("\r\n") + "\n" for line in before]
            after = [line.rstrip("\r\n") + "\n" for line in after]
            out.writelines(difflib.unified_diff(before, after, f"original/{name}", f"final/{name}"))


def main() -> int:
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(
        "# Дополнительный фактический отчёт — ДЗ 6\n\n"
        "Диагностики получены реальными запусками. Исходный код не исполняется; "
        "он только анализируется во временном каталоге. Абсолютные пути корня "
        "проверяемого проекта заменены на `<project>`.\n\n"
        f"Python: `{sys.version.split()[0]}`. Platform: `{sys.platform}`.\n\n"
        "## Версии инструментов\n\n", encoding="utf-8",
    )
    missing = []
    for package in PACKAGES:
        try:
            append(f"- `{package}=={version(package)}`\n")
        except PackageNotFoundError:
            append(f"- `{package}`: not installed\n")
            missing.append(package)
    if missing:
        print("Missing packages: " + ", ".join(missing), file=sys.stderr)
        append("\n**Incomplete run:** missing dependencies.\n")
        return 2

    with tempfile.TemporaryDirectory(prefix="hw6-analysis-") as tmp:
        original, repaired, prior_tests = (Path(tmp) / name for name in ("original", "syntax-only", "tests-before"))
        extract_reference(SCRIPTS / "reference_task6.zip", original)
        write_diff(original)
        before = section("A. Исходный архив без исправлений", ORIGINAL_CHECKS, original)
        append("\nИсходная ошибка отступа может мешать анализаторам разобрать файл. "
               "Для обнаружения остальных дефектов отдельно создана копия, в которой "
               "исправлен только отступ объявления `call_register`. Конфигурация "
               "и остальные строки исходного кода не меняются.\n")
        shutil.copytree(original, repaired)
        manager = repaired / "src/ru/hse/client/AccountManager.py"
        data = manager.read_bytes()
        target = b"\ndef call_register("
        if data.count(target) != 1:
            raise RuntimeError("Unexpected original AccountManager.py; cannot reproduce syntax-only baseline")
        manager.write_bytes(data.replace(target, b"\n    def call_register(", 1))
        syntax_only = section("B. Исходный код после исправления только отступа", ORIGINAL_CHECKS, repaired)
        extract_reference(SCRIPTS / "reference_tests_before.zip", prior_tests)
        append("\nСнимок тестов до удаления неиспользуемых локальных переменных, "
               "после исправления запуска Java-сервера и добавления теста нулевой сессии.\n")
        test_before = section("C. Дополнительный анализ тестов до очистки", TEST_CHECKS, prior_tests)

    final = section("D. Итоговая обязательная цепочка", CHECKS, ROOT)
    test_after = section("E. Дополнительный анализ итоговых тестов", TEST_CHECKS, ROOT)
    collection = section("F. Обнаружение тестов pytest", [("Pytest collection", ["-m", "pytest", "--collect-only", "-q"])], ROOT)
    append("\n## Сводка кодов завершения\n\n"
           "| Проверка | Исходный архив | Только отступ | Итоговый код |\n"
           "|---|---:|---:|---:|\n")
    for name, _ in ORIGINAL_CHECKS:
        append(f"| {name} | {before[name][0]} | {syntax_only[name][0]} | {final[name][0]} |\n")
    append(f"| Pytest | Не запускался | Не запускался | {final['Pytest'][0]} |\n\n"
           "Дополнительные проверки тестов не входят в обязательную цепочку. "
           "Код 1 при найденных замечаниях анализатора — не успешное прохождение, "
           "а результат, требующий разбора. Никакие правила или уровни серьёзности "
           "для tests не исключаются.\n\n"
           "| Анализ tests | До очистки | После очистки |\n|---|---|---|\n")
    for name, _ in TEST_CHECKS:
        c1, o1 = test_before[name]
        c2, o2 = test_after[name]
        details = f"; {bandit_counts(o1)}" if name.startswith("Bandit") else ""
        details2 = f"; {bandit_counts(o2)}" if name.startswith("Bandit") else ""
        append(f"| {name} | {c1}{details} | {c2}{details2} |\n")
    append("\nПолное сравнение исходного и итогового кода: `source-changes.diff`. "
           "Фактический отчёт успешного GitHub Actions необходимо скачать отдельно.\n")

    # Preserve and distinguish the actual exit codes. Vulture uses 3 for found
    # unused code; Bandit uses 1 for findings. Check that tools actually ran.
    all_groups = (before, syntax_only, test_before, final, test_after, collection)
    invocation_problem = any(code in (124, 127) or code < 0
                             for group in all_groups for code, _ in group.values())
    expected_test_codes = {"Vulture (tests)": (0, 3), "Bandit (tests)": (0, 1)}
    extra_failure = any(group[name][0] not in expected_test_codes[name]
                        for group in (test_before, test_after) for name, _ in TEST_CHECKS)
    final_failure = any(code != 0 for code, _ in final.values()) or collection["Pytest collection"][0] != 0
    if invocation_problem or extra_failure or final_failure:
        append("\n**INCOMPLETE / FAILED:** invocation, additional scan, or mandatory check failed; review the outputs.\n")
        print(f"Reports: {REPORT} and {DIFF}; review failures.", flush=True)
        return 1
    append("\n**Mandatory checks: PASSED.** Additional findings (if present) are retained for analysis.\n")
    print(f"Reports: {REPORT} and {DIFF}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
