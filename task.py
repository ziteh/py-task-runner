#!/usr/bin/env python3
"""py-task-runner."""

import inspect
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from typing import TypeVar

ROOT = Path(__file__).resolve().parent
TASKS: dict[str, Callable[..., None]] = {}
ALIASES: dict[str, str] = {}
F = TypeVar("F", bound=Callable[..., None])
verbose = False


def task(fn: F) -> F:
    TASKS[getattr(fn, "__name__").replace("_", "-")] = fn  # noqa: B009
    return fn


def alias(*names: str) -> Callable[[F], F]:
    def decorate(fn: F) -> F:
        for name in names:
            if name in ALIASES:
                raise ValueError(f"duplicate alias: '{name}'")
            ALIASES[name] = getattr(fn, "__name__").replace("_", "-")  # noqa: B009
        return fn

    return decorate


def run(*cmd: str) -> None:
    if verbose:
        print("$", subprocess.list2cmdline(cmd), file=sys.stderr, flush=True)
    subprocess.run(cmd, cwd=ROOT, check=True)


# Define tasks begin. The function name is the task name, the docstring is its help.


@task
def task_name(*args: str) -> None:
    """Help message."""
    run("echo", *args)


@task
@alias("st")
def status() -> None:
    """Show git working tree status."""
    run("git", "status", "--short", "--branch")


@task
def info() -> None:
    """Show git status and recent commits."""
    status()
    task_name("hello", "world")


# Define tasks end.


def usage() -> None:
    print(f"{__doc__} Usage: {Path(__file__).name} [-v|--verbose] <task> [args...]\n")
    labels = {}
    for name in TASKS:
        aliases = ", ".join(a for a, target in ALIASES.items() if target == name)
        labels[name] = f"{name} ({aliases})" if aliases else name
    width = max(map(len, labels.values()), default=0)
    for name, fn in TASKS.items():
        summary = (inspect.getdoc(fn) or "").partition("\n")[0]
        print(f"  {labels[name]:<{width}}  {summary}")


def main(argv: list[str]) -> int:
    global verbose
    verbose = argv[:1] in (["-v"], ["--verbose"])
    if verbose:
        argv = argv[1:]
    if not argv or argv[0] in ("-h", "--help"):
        usage()
        return 0
    name, *args = argv
    fn = TASKS.get(ALIASES.get(name, name))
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
        return e.returncode if e.returncode >= 0 else 128 - e.returncode
    except FileNotFoundError as e:
        print(f"{name}: {e}", file=sys.stderr)
        return 127
    except KeyboardInterrupt:
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
