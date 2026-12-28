import contextlib
import io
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


if __name__ == "__main__":
    unittest.main()
