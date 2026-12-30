import os
import tempfile
import unittest
from pathlib import Path

from backend import app as z1


class Z1LogicTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.old_path = z1.DB_PATH
        z1.DB_PATH = Path(self.temp_dir.name) / "test.sqlite3"
        z1.init_db()

    def tearDown(self):
        z1.DB_PATH = self.old_path
        self.temp_dir.cleanup()

    def test_normalize(self):
        self.assertEqual(z1.normalize("What IS a neuron?!"), "what is a neuron")

    def test_exact_similarity(self):
        self.assertEqual(z1.similarity("What is Python?", "What is Python?"), 1.0)

    def test_learn_and_retrieve(self):
        with z1.connect() as db:
            db.execute(
                "INSERT INTO knowledge (question, normalized_question, answer, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
                ("What is photosynthesis?", z1.normalize("What is photosynthesis?"), "Plants convert light energy into chemical energy.", "now", "now"),
            )
        found = z1.find_knowledge("Explain photosynthesis")
        self.assertIsNotNone(found)
        self.assertIn("Plants convert", found["answer"])

    def test_starter_knowledge_exists(self):
        self.assertIsNotNone(z1.find_knowledge("What is a neuron?"))


if __name__ == "__main__":
    unittest.main()
