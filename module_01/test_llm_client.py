"""Проверка переключения без сети и без расхода токенов."""
import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import llm_client as app


class TestFallback(unittest.TestCase):
    def setUp(self):
        env = patch.dict(app.os.environ, {"GIGACHAT_CREDENTIALS": "primary"}, clear=True)
        env.start()
        self.addCleanup(env.stop)
        self.output = io.StringIO()

    @patch.object(app, "call_gigachat")
    def test_primary(self, api):
        result, provider, latency = app.ask_llm("вопрос")
        self.assertIs(result, api.return_value)
        self.assertEqual(provider, "GigaChat")
        self.assertGreaterEqual(latency, 0)
        api.assert_called_once_with("вопрос", model="GigaChat-2", credentials="primary")

    @patch.object(app, "call_gigachat")
    def test_backup_key_and_same_question(self, api):
        app.os.environ["GIGACHAT_BACKUP_CREDENTIALS"] = "backup"
        for error in (TimeoutError, ConnectionError, ValueError, RuntimeError):
            with self.subTest(error=error), redirect_stdout(self.output):
                api.reset_mock()
                api.side_effect = [error("private message"), {"answer": "ok"}]
                result, provider, _ = app.ask_llm("вопрос")
                self.assertEqual(result["answer"], "ok")
                self.assertEqual(provider, "GigaChat-2-Pro")
                self.assertEqual(api.call_count, 2)
                api.assert_called_with("вопрос", model="GigaChat-2-Pro", credentials="backup")
                self.assertNotIn("private message", self.output.getvalue())

    @patch.object(app, "call_gigachat")
    def test_demo_preserves_key(self, api):
        api.side_effect = [ValueError(), {}]
        with redirect_stdout(self.output):
            app.ask_llm("вопрос", demo_failure=True)
        self.assertNotEqual(api.call_args_list[0].kwargs["credentials"], "primary")
        self.assertEqual(api.call_args_list[1].kwargs["credentials"], "primary")
        self.assertEqual(app.os.environ["GIGACHAT_CREDENTIALS"], "primary")

    @patch.object(app, "call_gigachat")
    def test_both_fail(self, api):
        api.side_effect = RuntimeError("private message")
        with redirect_stdout(self.output):
            self.assertEqual(app.main(), 1)
        self.assertEqual(api.call_count, 2)
        self.assertNotIn("private message", self.output.getvalue())

    def test_missing_credentials(self):
        app.os.environ.clear()
        with patch.object(app, "GigaChat") as client, redirect_stdout(self.output):
            self.assertEqual(app.main(), 1)
            client.assert_not_called()


if __name__ == "__main__":
    unittest.main()
