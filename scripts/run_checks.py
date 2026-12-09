"""Run the six required analyzers, then pytest; keep every exit code."""

import argparse
import shlex
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CHECKS = [
    ("Black", ["-m", "black", "--check", "--diff", "src"]),
    ("Flake8", ["-m", "flake8", "src", "--extend-ignore=CCR001"]),
    (
        "Cognitive complexity",
        ["-m", "flake8", "src", "--max-cognitive-complexity=7", "--select=CCR001"],
    ),
    ("Pyrefly", ["pyrefly", "check"]),
    ("Vulture", ["-m", "vulture", "src", "vulture_whitelist.py"]),
    ("Bandit", ["-m", "bandit", "-r", "src"]),
    ("Pytest", ["-m", "pytest", "-q"]),
]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="reports/static-analysis.md")
    args = parser.parse_args()
    output = ROOT / args.output
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("# Static analysis and test results\n", encoding="utf-8")
    failures = []
    for name, arguments in CHECKS:
        if name == "Pyrefly":
            executable = Path(sys.executable).with_name(
                "pyrefly.exe" if sys.platform == "win32" else "pyrefly"
            )
            command = [str(executable), *arguments[1:]]
            display = shlex.join(arguments)
        else:
            command = [sys.executable, *arguments]
            display = shlex.join(["python", *arguments])
        print(f"\n=== {name}: {display} ===", flush=True)
        try:
            result = subprocess.run(
                command,
                cwd=ROOT,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                encoding="utf-8",
                errors="replace",
                check=False,
            )
        except OSError as exc:
            result = subprocess.CompletedProcess(command, 127, stdout=str(exc))
        print(result.stdout, end="" if result.stdout.endswith("\n") else "\n")
        print(f"Exit code: {result.returncode}", flush=True)
        if result.returncode != 0:
            failures.append(name)
        with output.open("a", encoding="utf-8") as report:
            report.write(f"\n## {name}\n\n")
            report.write(f"Command: `{display}`\n\n")
            report.write(f"Exit code: **{result.returncode}**\n\n")
            report.write("~~~~text\n" + result.stdout.rstrip() + "\n~~~~\n")
    with output.open("a", encoding="utf-8") as report:
        if failures:
            report.write("\n**FAILED:** " + ", ".join(failures) + "\n")
        else:
            report.write("\n**PASSED:** all checks returned 0.\n")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
