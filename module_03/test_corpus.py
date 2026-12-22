"""Проверки занятий 5 и 6 без загрузки моделей и запросов к API."""
import unittest

import generate_corpus as gen
import parse_documents as pdf
from ingestion import chunk_text


class TestCorpus(unittest.TestCase):
    def test_clean_text(self):
        self.assertEqual(pdf.clean_text(" a  b\t c\n\n\n d  "), "a b c\n\nd")

    def test_text_layer(self):
        self.assertFalse(pdf.has_text_layer("", 0))
        self.assertFalse(pdf.has_text_layer("a" * 399, 2))
        self.assertTrue(pdf.has_text_layer("a" * 400, 2))

    def test_equipment(self):
        self.assertEqual(gen.validate_equipment_id("KM 101"), "КМ-101")
        self.assertIsNone(gen.validate_equipment_id("ZZ-999"))

    def test_json(self):
        self.assertEqual(gen.extract_json_array('ответ: ```json\n[{"a":1}]\n```'), [{"a": 1}])
        self.assertEqual(gen.extract_json_array("ответ: [1,2] конец"), [1, 2])
        for bad in ("не JSON", "[1,]", "{}", None):
            self.assertIsNone(gen.extract_json_array(bad))

    def test_overlap(self):
        pieces = chunk_text("абвгд" * 100, 200, 50)
        self.assertEqual(list(map(len, pieces)), [200, 200, 200, 50])
        self.assertEqual(chunk_text("0123456789", 5, 2), ["01234", "34567", "6789", "9"])

    def test_contiguous(self):
        text = "абвгд" * 100
        self.assertEqual("".join(chunk_text(text, 200, 0)), text)

    def test_bad_parameters(self):
        for size, overlap in [(200, 200), (5, 8), (0, 0), (5, -1)]:
            with self.assertRaises(ValueError):
                chunk_text("abc", size, overlap)

    def test_blank(self):
        for text in ("", "     ", "\n\t "):
            self.assertEqual(chunk_text(text, 2, 1), [])
