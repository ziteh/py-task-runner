import contextlib
import io
import signal
import sys
import unittest

import task


class MainTest(unittest.TestCase):
    def call(self, *argv):
        with (
            contextlib.redirect_stdout(io.StringIO()),
            contextlib.redirect_stderr(io.StringIO()),
        ):
            return task.main(list(argv))

    def test_exit_codes(self):
        task.TASKS["fail"] = lambda: task.run(
            sys.executable, "-c", "import sys; sys.exit(3)"
        )
        self.addCleanup(task.TASKS.pop, "fail")
        self.assertEqual(self.call(), 0)
        self.assertEqual(self.call("no-such-task"), 2)
        self.assertEqual(self.call("status", "extra"), 2)
        self.assertEqual(self.call("fail"), 3)
        self.assertEqual(self.call("-v", "fail"), 3)
        self.assertTrue(task.verbose)

    def test_signal_and_missing_command(self):
        kill_self = "import os, signal; os.kill(os.getpid(), signal.SIGTERM)"
        task.TASKS["killed"] = lambda: task.run(sys.executable, "-c", kill_self)
        task.TASKS["missing"] = lambda: task.run("no-such-command")
        self.addCleanup(task.TASKS.pop, "killed")
        self.addCleanup(task.TASKS.pop, "missing")
        self.assertEqual(self.call("killed"), 128 + signal.SIGTERM)
        self.assertEqual(self.call("missing"), 127)

    def test_alias(self):
        calls = []
        task.TASKS["long-name"] = lambda *args: calls.append(args)
        self.addCleanup(task.TASKS.pop, "long-name")
        task.alias("ln")(long_name)
        self.addCleanup(task.ALIASES.pop, "ln")
        self.assertEqual(self.call("ln", "x"), 0)
        self.assertEqual(calls, [("x",)])
        with self.assertRaises(ValueError):
            task.alias("ln")(long_name)

    def test_aliases_do_not_shadow_tasks(self):
        self.assertFalse(task.ALIASES.keys() & task.TASKS.keys())
        self.assertLessEqual(set(task.ALIASES.values()), task.TASKS.keys())


def long_name():
    pass


if __name__ == "__main__":
    unittest.main()
