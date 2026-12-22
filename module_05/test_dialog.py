import unittest

from langchain_core.runnables import RunnableLambda

import rag_lcel as dialog
import multi_chain as router


class DialogTests(unittest.TestCase):
    def test_window(self):
        pair = [dialog.HumanMessage(content="Вопрос"), dialog.AIMessage(content="Ответ")]
        history = pair * 5
        self.assertEqual(dialog.trim_history(history, 3), pair)
        self.assertEqual(dialog.trim_history(history, 0), [])
        self.assertEqual(len(history), 10)

    def test_first_question(self):
        question = dialog.DIALOG[0]
        self.assertEqual(dialog.dialog_step(question, [], None)["standalone"], question)

    def test_equipment(self):
        for question in ("KM-101", "км 101", "КТ-500.2."):
            self.assertTrue(router.mentions_equipment(question))

    def test_no_model(self):
        chain = router.build_router_chain(RunnableLambda(lambda _: self.fail("Вызвана модель")))
        for text, route in [("Искрит датчик КМ-101", "safety -> человеку"), ("?", "уточнить")]:
            self.assertEqual(chain.invoke({"question": text})["route"], route)

    def test_control_set(self):
        errors = []
        for example in router.CASES:
            q = example["question"]
            actual = "уточнить" if len(q.strip()) < router.MIN_QUESTION_LEN else router.classify(q)
            if actual != example["route"]:
                errors.append(q)
        self.assertEqual(errors, ["Где купить газету у проходной?"])
