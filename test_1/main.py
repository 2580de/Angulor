from pathlib import Path
import pandas as pd

from src.validate import validate_accounts, validate_observations
from src.features import pairwise_tfidf, tag_overlap
from src.report import write_report

ROOT = Path(__file__).parent
accounts = pd.read_csv(ROOT / "data/accounts.csv").fillna("")
observations = pd.read_csv(ROOT / "data/observations.csv").fillna("")

validate_accounts(accounts)
validate_observations(observations, set(accounts["account_id"]))

usable, pairs = pairwise_tfidf(accounts)
tags = tag_overlap(observations) if len(observations) else []

write_report(accounts, pairs, tags, ROOT / "outputs")
print(f"Registered accounts: {len(accounts)}")
print(f"Usable transcripts: {len(usable)}")
print(f"Text pairs generated: {len(pairs)}")
print("Outputs written to outputs/")
print("Interpretation: similarity scores are screening signals, not factual findings.")
