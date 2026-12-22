"""Локальные проверки без обращений к API."""
import io
import json
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import prompt_lab
import structured_output as app


def reply(code=None, **changes):
    data = dict(category="инцидент", equipment_id=code, priority="средний", summary="Сбой")
    return json.dumps({**data, **changes}, ensure_ascii=False)


class TestTickets(unittest.TestCase):
    def setUp(self):
        capture = redirect_stdout(io.StringIO())
        capture.__enter__()
        self.addCleanup(capture.__exit__, None, None, None)

    def test_prompts(self):
        self.assertNotIn("___", prompt_lab.FEW_SHOT)
        self.assertGreaterEqual(prompt_lab.FEW_SHOT.count("->"), 4)
        self.assertEqual(prompt_lab.pick_category("Категория: ДОСТУП."), "доступ")
        self.assertEqual(len(prompt_lab.TICKETS), 12)

    def test_json_and_optional_code(self):
        self.assertIsNone(app.parse_ticket("```json\n" + reply() + "\n```").equipment_id)

    def test_bad_output(self):
        for raw in [None, "", "не JSON", "{bad}", "{}", reply("ГМ-9"),
                    reply(priority="критический"), reply(category="неизвестно"),
                    reply(summary=" " * 8), reply(summary="я" * 121), reply(extra=True)]:
            with self.subTest(raw=raw):
                self.assertIsNone(app.parse_ticket(raw))

    def test_registry(self):
        for code in ["КМ-101", "км 101", "KM-101", "КМ101", "КМ‑101"]:
            self.assertEqual(app.parse_ticket(reply(code)).equipment_id, "КМ-101")
        for item in app.REGISTRY:
            self.assertEqual(app.parse_ticket(reply(item["id"])).equipment_id, item["id"])

    @patch.object(app, "ask_model")
    def test_manual_review_before_request(self, ask):
        for index in (2, 3):
            self.assertIsNone(app.process_ticket(app.MESSY[index]["text"]))
        ask.assert_not_called()

    @patch.object(app, "ask_model")
    def test_wrong_or_missing_source(self, ask):
        for text, code in [("Гул в цехе", "КМ-101"), ("Сбой П-7", "КМ-101"),
                           ("Сбой ГМ-9", None), ("П-7 и КМ-101 стоят", "П-7")]:
            ask.return_value = reply(code)
            self.assertIsNone(app.process_ticket(text))

    @patch.object(app, "ask_model")
    def test_batch(self, ask):
        ask.side_effect = [reply("КМ-101"), reply(), reply("КМ101"), reply("ГМ-9")]
        accepted = [x["id"] for x in app.MESSY if app.process_ticket(x["text"])]
        self.assertEqual(accepted, ["m1", "m2", "m5"])
        self.assertEqual(ask.call_count, 4)
