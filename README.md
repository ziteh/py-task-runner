# py-task-runner

Run tasks on a computer that already has Python 3.9+ installed without needing to install additional dependencies.

## Usage

1. Download [`task.py`](task.py) into your repo.
2. [Defining tasks](#defining-tasks).
3. List all available tasks.

    ```sh
    python3 task.py
    # or
    python3 task.py --help
    ```

4. Run a task.

    ```sh
    python3 task.py <task> [args...]
    # or, to print each command before it runs
    python3 task.py --verbose <task> [args...]
    ```

## Defining tasks

Add a function decorated with `@task` to `task.py`. The function name is the task name (`_` becomes `-`), and the first line of the docstring is its help text.

```python
# task.py

@task
def task_name(*args: str) -> None:
    """Help message."""
    run("echo", *args)
```

Add `@alias` to give a task other names.

```python
@task
@alias("t", "tn")
def task_name() -> None:
    """Help message."""
```

Commands run in the directory containing `task.py`, without a shell, so pipes, `&&` and globs are not interpreted. A failing command stops the task and its exit code is returned.
