#!/usr/bin/env python3
"""Project task runner."""

import inspect
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from typing import TypeVar

ROOT = Path(__file__).resolve().parent
TASKS: dict[str, Callable[..., None]] = {}
F = TypeVar("F", bound=Callable[..., None])
verbose = False


def task(fn: F) -> F:
    TASKS[getattr(fn, "__name__").replace("_", "-")] = fn  # noqa: B009
    return fn


def run(*cmd: str) -> None:
    if verbose:
        print("$", subprocess.list2cmdline(cmd), file=sys.stderr, flush=True)
    subprocess.run(cmd, cwd=ROOT, check=True)


# Define tasks begin. The function name is the task name, the docstring is its help.


@task
def test(*args: str) -> None:
    """Run tests; extra args go to unittest."""
    run(sys.executable, "-m", "unittest", *args)


@task
def compile_check() -> None:
    """Check that Python files compile."""
    run(sys.executable, "-m", "compileall", "-q", "-x", r"[\\/]\.", ".")


@task
def check() -> None:
    """Run all checks."""
    compile_check()
    test()


# Define tasks end.


def usage() -> None:
    print(f"{__doc__} Usage: {Path(__file__).name} [-v|--verbose] <task> [args...]\n")
    width = max(map(len, TASKS), default=0)
    for name, fn in TASKS.items():
        summary = (inspect.getdoc(fn) or "").partition("\n")[0]
        print(f"  {name:<{width}}  {summary}")


def main(argv: list[str]) -> int:
    global verbose
    verbose = argv[:1] in (["-v"], ["--verbose"])
    if verbose:
        argv = argv[1:]
    if not argv or argv[0] in ("-h", "--help"):
        usage()
        return 0
    name, *args = argv
    fn = TASKS.get(name)
    if fn is None:
        print(
            f"unknown task: '{name}'. use -h or --help to see available tasks.",
            file=sys.stderr,
        )
        return 2
    try:
        inspect.signature(fn).bind(*args)
    except TypeError as e:
        print(f"{name}: {e}", file=sys.stderr)
        return 2
    try:
        fn(*args)
    except subprocess.CalledProcessError as e:
        return e.returncode
    except KeyboardInterrupt:
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
