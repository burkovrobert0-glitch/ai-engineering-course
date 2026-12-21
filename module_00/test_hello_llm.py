"""Проверки без сети и без чтения ключей из .env."""

import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import hello_llm as app


class TestRun(unittest.TestCase):
    def run_app(self, key, compare, responses):
        output = io.StringIO()
        with (
            patch.object(app, "load_dotenv"),
            patch.dict(app.os.environ, {"GIGACHAT_CREDENTIALS": key}, clear=True),
            patch.object(app, "call_gigachat", side_effect=responses) as call,
            redirect_stdout(output),
        ):
            status = app.main(compare)
        return status, output.getvalue(), call.call_args_list

    def setUp(self):
        self.result = {"answer": "Пример", "tokens": 42, "latency": 1.25}

    def test_single(self):
        status, output, calls = self.run_app("dummy", False, [self.result])
        self.assertEqual(status, 0)
        self.assertEqual(len(calls), 1)
        self.assertIn("Токены: 42", output)
        self.assertIn("1.25 с", output)

    def test_compare(self):
        status, _, calls = self.run_app("dummy", True, [self.result] * 2)
        self.assertEqual(status, 0)
        self.assertEqual([c.args[:2] for c in calls], [(app.QUESTION, m) for m in app.MODELS])

    def test_missing_key(self):
        status, output, calls = self.run_app(" ", False, [])
        self.assertEqual(status, 1)
        self.assertFalse(calls)
        self.assertIn("GIGACHAT_CREDENTIALS", output)

    def test_partial_failure(self):
        status, output, calls = self.run_app("dummy", True, [RuntimeError("dummy"), self.result])
        self.assertEqual(status, 1)
        self.assertEqual(len(calls), 2)
        self.assertNotIn("dummy", output)
        self.assertIn("Пример", output)


if __name__ == "__main__":
    unittest.main()
