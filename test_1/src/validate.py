import pandas as pd

ACCOUNT_COLUMNS = {
    "account_id", "broadcaster", "source_url", "transcript_status",
    "transcript_text", "interviewer_prompt_separated"
}
OBS_COLUMNS = {
    "observation_id", "account_id", "category", "normalized_claim",
    "corroboration_status", "source_url"
}
VALID_STATUS = {"full", "partial", "summary_only", "not_available"}


def validate_accounts(df):
    missing = ACCOUNT_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"accounts.csv missing columns: {sorted(missing)}")
    if df["account_id"].duplicated().any():
        raise ValueError("account_id values must be unique: one row per interviewee")
    invalid = set(df["transcript_status"].dropna()) - VALID_STATUS
    if invalid:
        raise ValueError(f"Invalid transcript_status values: {sorted(invalid)}")
    if (df["source_url"].fillna("").str.strip() == "").any():
        raise ValueError("Every account needs a source_url")
    return True


def validate_observations(obs, account_ids):
    missing = OBS_COLUMNS - set(obs.columns)
    if missing:
        raise ValueError(f"observations.csv missing columns: {sorted(missing)}")
    unknown = set(obs["account_id"].dropna()) - set(account_ids)
    if unknown:
        raise ValueError(f"Observations reference unknown account IDs: {sorted(unknown)}")
    return True
