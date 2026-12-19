import unittest
import pandas as pd
from src.features import clean_text, pairwise_tfidf, tag_overlap


class FeatureTests(unittest.TestCase):
    def test_clean_text(self):
        self.assertEqual(clean_text("  HELLO   world "), "hello world")

    def test_pairwise_requires_separated_prompts(self):
        df = pd.DataFrame([
            {"account_id": "A001", "transcript_text": "I felt confused",
             "transcript_status": "full", "interviewer_prompt_separated": "yes"},
            {"account_id": "A002", "transcript_text": "I felt uncertain",
             "transcript_status": "full", "interviewer_prompt_separated": "no"},
            {"account_id": "A003", "transcript_text": "I asked for help",
             "transcript_status": "partial", "interviewer_prompt_separated": "yes"}
        ])
        usable, pairs = pairwise_tfidf(df)
        self.assertEqual(set(usable.account_id), {"A001", "A003"})
        self.assertEqual(len(pairs), 1)

    def test_tag_overlap(self):
        obs = pd.DataFrame([
            {"account_id": "A001", "category": "sensory_observation"},
            {"account_id": "A001", "category": "emotional_response"},
            {"account_id": "A002", "category": "sensory_observation"}
        ])
        result = tag_overlap(obs)
        self.assertEqual(result[0]["tag_jaccard"], 0.5)


if __name__ == "__main__":
    unittest.main()
