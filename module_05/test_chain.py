import unittest
from unittest.mock import patch

from langchain_core.runnables import RunnableLambda

import simple_chain as chain


class RoutingTests(unittest.TestCase):
    def test_category(self):
        for text, expected in [
            ("Доступ. Категория: «ИНЦИДЕНТ».", "инцидент"),
            ("документация или регламент", "документация"),
            ("недоступно", "не определено"),
        ]:
            self.assertEqual(chain.pick_category(text), expected)

    def test_unknown(self):
        card = chain.route_answer({"category": "не определено"}, None)
        self.assertEqual(card["action"], "специалисту")
        self.assertEqual(card["sources"], [])

    def test_missing_source(self):
        model = RunnableLambda(lambda _: "регламент")
        with patch.object(chain, "rag_answer", return_value={"sources": [], "answer": "Нет"}):
            result = chain.build_full_chain(model).invoke({"question": "Отпуск?"})
        self.assertEqual(result["action"], "специалисту")
