#!/usr/bin/env python3
"""Initialize a Python project with uv, ruff, pytest, and hatchling."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def ask_type_checker() -> str:
    """Ask user to choose between mypy and ty for type checking."""
    print("\nType checker options:")
    print("  1. mypy (mature, pydantic plugin support)")
    print("  2. ty (experimental, from Astral/ruff team)")
    print()

    while True:
        choice = input("Choose type checker [1/2] (default: 1): ").strip()
        if choice in ("", "1"):
            return "mypy"
        if choice == "2":
            return "ty"
        print("Invalid choice. Enter 1 or 2.")


def run(cmd: list[str], check: bool = True) -> subprocess.CompletedProcess[str]:
    """Run a command and return the result."""
    print(f"  $ {' '.join(cmd)}")
    return subprocess.run(cmd, check=check, text=True, capture_output=True)


def create_pyproject_toml(project_name: str, type_checker: str) -> str:
    """Generate pyproject.toml content with ruff config."""
    pkg_name = project_name.replace("-", "_")

    type_checker_dep = "mypy>=1.14.0" if type_checker == "mypy" else "ty>=0.1.0"

    mypy_section = ""
    if type_checker == "mypy":
        mypy_section = '''
[tool.mypy]
python_version = "3.12"
strict = true
disallow_untyped_defs = true
disallow_incomplete_defs = true
check_untyped_defs = true
plugins = ["pydantic.mypy"]

[[tool.mypy.overrides]]
module = ["tests.*"]
disallow_untyped_defs = false
'''

    return f'''[project]
name = "{project_name}"
version = "0.1.0"
description = ""
readme = "README.md"
requires-python = ">=3.12"
dependencies = []

[project.optional-dependencies]
dev = [
    "pytest>=8.3.0",
    "pytest-asyncio>=0.25.0",
    "ruff>=0.9.0",
    "{type_checker_dep}",
]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["src/{pkg_name}"]

[tool.pytest.ini_options]
asyncio_mode = "auto"
testpaths = ["tests"]

[tool.ruff]
target-version = "py312"
line-length = 88
src = ["src"]

[tool.ruff.lint]
select = [
    "F",      # Pyflakes
    "W",      # pycodestyle warnings
    "E",      # pycodestyle errors
    "I",      # isort
    "UP",     # pyupgrade
    "C4",     # flake8-comprehensions
    "FA",     # flake8-future-annotations
    "ISC",    # flake8-implicit-str-concat
    "ICN",    # flake8-import-conventions
    "RET",    # flake8-return
    "SIM",    # flake8-simplify
    "TID",    # flake8-tidy-imports
    "TC",     # flake8-type-checking
    "PTH",    # flake8-use-pathlib
    "B",      # flake8-bugbear
    "A",      # flake8-builtins
    "ASYNC",  # flake8-async
    "S",      # flake8-bandit (security)
    "PL",     # pylint
    "PERF",   # perflint
    "RUF",    # Ruff-specific
]
ignore = [
    "S101",     # assert OK in tests
    "PLR2004",  # magic value comparisons OK
    "PLR0913",  # too many arguments OK
]

[tool.ruff.lint.per-file-ignores]
"tests/**/*.py" = ["S101", "PLR2004"]

[tool.ruff.lint.isort]
known-first-party = ["{pkg_name}"]
{mypy_section}'''


def create_claude_md(type_checker: str) -> str:
    """Generate CLAUDE.md content for Python projects."""
    type_cmd = "uv run mypy src/" if type_checker == "mypy" else "uv run ty check src/"

    return f'''# Python Project Standards

This project uses **uv** for package management and **ruff** for linting/formatting.

## Quick Reference

- **Install deps**: `uv sync --all-extras`
- **Format code**: `uv run ruff format .`
- **Lint code**: `uv run ruff check .`
- **Fix lint issues**: `uv run ruff check --fix .`
- **Type check**: `{type_cmd}`
- **Run tests**: `uv run pytest`

---

## Core Principles

Write code that is **readable, type-safe, and maintainable**.

### Type Safety

- Use type hints for all function signatures
- Prefer `from __future__ import annotations` at the top of files
- Use `Unknown` over `Any` when the type is genuinely unknown
- Leverage TypeGuards and type narrowing over assertions

### Modern Python

- Target Python 3.12+
- Use `pathlib.Path` instead of `os.path`
- Use f-strings over `.format()` or `%` formatting
- Use `async/await` for concurrent I/O
- Prefer `for x in iterable` over `for i in range(len(iterable))`

### Project Structure

```
src/
  package_name/
    __init__.py
    ...
tests/
  __init__.py
  test_*.py
```

### Error Handling

- Raise specific exceptions with descriptive messages
- Use early returns to reduce nesting
- Handle errors at appropriate boundaries

### Testing

- Write tests in `tests/` directory
- Use `pytest` with async support via `pytest-asyncio`
- Keep tests focused and independent

### Security

- Never commit secrets or credentials
- Validate user input at system boundaries
- Use `secrets` module for cryptographic randomness

---

Most formatting and lint issues are auto-fixable. Run `uv run ruff check --fix . && uv run ruff format .` before committing.
'''


def main() -> int:
    """Main entry point."""
    print("=== Python Project Initializer ===\n")

    # Get project name from current directory
    cwd = Path.cwd()
    project_name = cwd.name
    print(f"Project: {project_name}")

    # Ask about type checker
    type_checker = ask_type_checker()
    print(f"\nUsing {type_checker} for type checking.\n")

    # Initialize with uv if not already done
    pyproject = cwd / "pyproject.toml"
    if not pyproject.exists():
        print("Initializing project with uv...")
        run(["uv", "init", "--lib"])

    # Create directory structure
    pkg_name = project_name.replace("-", "_")
    src_dir = cwd / "src" / pkg_name
    tests_dir = cwd / "tests"

    src_dir.mkdir(parents=True, exist_ok=True)
    tests_dir.mkdir(exist_ok=True)

    # Create __init__.py files
    init_file = src_dir / "__init__.py"
    if not init_file.exists():
        init_file.write_text('"""Package."""\n')

    test_init = tests_dir / "__init__.py"
    if not test_init.exists():
        test_init.write_text("")

    # Write pyproject.toml with full config
    print("Writing pyproject.toml with ruff config...")
    pyproject.write_text(create_pyproject_toml(project_name, type_checker))

    # Write CLAUDE.md
    print("Writing CLAUDE.md...")
    claude_md = cwd / "CLAUDE.md"
    claude_md.write_text(create_claude_md(type_checker))

    # Create .python-version
    python_version = cwd / ".python-version"
    if not python_version.exists():
        python_version.write_text("3.12\n")

    # Install dependencies
    print("\nInstalling dependencies...")
    run(["uv", "sync", "--all-extras"])

    print("\n=== Done! ===")
    print(f"\nNext steps:")
    print(f"  cd {project_name}")
    print(f"  uv run pytest")
    print(f"  uv run ruff check .")

    return 0


if __name__ == "__main__":
    sys.exit(main())
