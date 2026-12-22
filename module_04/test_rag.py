"""Проверки без доступа к модели, Qdrant и сетевым сервисам."""
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import evaluate_rag as ev
import rag_assistant as rag


def hit(doc, date="", score=0.8):
    return SimpleNamespace(score=score, payload={
        "doc_id": doc, "date": date, "section": "раздел 1", "text": "Срок 5 дней",
    })


class RagTests(unittest.TestCase):
    def test_gate(self):
        self.assertFalse(rag.confidence_gate([]))
        self.assertFalse(rag.confidence_gate([hit("A", score=rag.MIN_SCORE - .001)]))
        self.assertTrue(rag.confidence_gate([hit("A", score=rag.MIN_SCORE)]))

    def test_no_model_on_empty(self):
        with patch.object(rag, "search", return_value=[]), patch.object(rag, "ask_model") as model:
            self.assertEqual(rag.answer(None, None, "Вопрос", "")["answer"], rag.REFUSAL_TEXT)
            model.assert_not_called()

    def test_locations(self):
        pdf = hit("PDF")
        pdf.payload["page"] = 3
        ctx = rag.format_context([pdf, hit("DOC")])
        self.assertIn("[1] Источник: PDF, стр. 3", ctx)
        self.assertIn("[2] Источник: DOC, раздел 1", ctx)
        messages = rag.build_prompt("Срок?", ctx)
        self.assertIn(rag.REFUSAL_TEXT, messages[0]["content"])
        self.assertIn(ctx, messages[1]["content"])

    def test_labels(self):
        for inside, text, sources, label in [
            (False, rag.REFUSAL_TEXT, [], "ok"),
            (False, "5 дней", [], "hallucination"),
            (True, rag.REFUSAL_TEXT, [], "over_refusal"),
            (True, "5 дней", ["B"], "retrieval_error"),
            (True, "6 дней", ["A"], "generation_error"),
            (True, "5 ДНЕЙ", ["A"], "ok"),
        ]:
            q = dict(in_corpus=inside, expected=["A"], must_contain="5 дней")
            self.assertEqual(ev.classify(q, [], dict(answer=text, sources=sources)), label)

    def test_version_order(self):
        old = hit("D-OLD", "2022-01-01", .9)
        current = hit("D", "2024-01-01", .6)
        other = hit("X", "2021-01-01", .7)
        self.assertEqual(ev.resolve_conflicts([old, other, current]), [other, current])
        self.assertEqual(ev.resolve_conflicts([current, other, old]), [current, other])

    def test_judge_bad_json(self):
        with patch.object(ev, "ask_model", return_value="???"):
            self.assertEqual(ev.llm_judge("?", "", "")["overall_verdict"], "error")

    def test_restore_after_exception(self):
        with patch.object(ev.ingestion, "build_index", return_value=({"alias": "test"}, [])) as build:
            with patch.object(ev, "run_eval", side_effect=RuntimeError):
                with self.assertRaises(RuntimeError):
                    ev.sweep_chunking(None, None, "test")
            self.assertEqual(build.call_count, 2)
            self.assertEqual((ev.ingestion.CHUNK_SIZE, ev.ingestion.OVERLAP), (600, 150))
