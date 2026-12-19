import unittest
import pandas as pd
from src.validate import validate_accounts, validate_observations


class ValidationTests(unittest.TestCase):
    def test_duplicate_accounts_rejected(self):
        df = pd.DataFrame([
            {"account_id": "A001", "broadcaster": "X", "source_url": "https://x.test",
             "transcript_status": "full", "transcript_text": "a",
             "interviewer_prompt_separated": "yes"},
            {"account_id": "A001", "broadcaster": "Y", "source_url": "https://y.test",
             "transcript_status": "full", "transcript_text": "b",
             "interviewer_prompt_separated": "yes"}
        ])
        with self.assertRaises(ValueError):
            validate_accounts(df)

    def test_observation_unknown_account_rejected(self):
        obs = pd.DataFrame([{
            "observation_id": "O1", "account_id": "A999",
            "category": "sensory_observation", "normalized_claim": "claim",
            "corroboration_status": "not_assessed", "source_url": "https://x.test"
        }])
        with self.assertRaises(ValueError):
            validate_observations(obs, {"A001"})


if __name__ == "__main__":
    unittest.main()
