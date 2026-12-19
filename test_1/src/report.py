from pathlib import Path
import pandas as pd


def write_report(accounts, pairs, tag_pairs, out_dir="outputs"):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(pairs, columns=[
        "account_a", "account_b", "cosine_similarity", "review_status"
    ]).to_csv(out / "text_similarity_pairs.csv", index=False)
    pd.DataFrame(tag_pairs, columns=[
        "account_a", "account_b", "tag_jaccard"
    ]).to_csv(out / "tag_overlap_pairs.csv", index=False)

    status = accounts["transcript_status"].value_counts(dropna=False).to_dict()
    usable_count = (
        accounts["transcript_text"].fillna("").str.strip().ne("")
        & accounts["interviewer_prompt_separated"].fillna("no").str.lower().eq("yes")
        & accounts["transcript_status"].isin(["full", "partial"])
    ).sum()
    lines = [
        "# Dataset quality report", "",
        f"- Registered accounts: {len(accounts)}",
        f"- Accounts with source URL: {accounts['source_url'].fillna('').str.strip().ne('').sum()}",
        f"- Usable full/partial transcripts with separated prompts: {usable_count}",
        "", "## Transcript status", ""
    ]
    lines.extend(f"- {key}: {value}" for key, value in status.items())
    lines.extend([
        "", "## Interpretation guardrails",
        "- Similarity is not proof of coordination, truth, or coincidence.",
        "- Shared interviewer prompts and repeated broadcast material can create artificial similarity.",
        "- Review the original source for every high-scoring pair.",
        "- Contradictions require manual claim-level review and context.",
        "- Do not estimate coincidence probabilities without a defensible baseline and sampling design."
    ])
    (out / "dataset_quality_report.md").write_text("\\n".join(lines), encoding="utf-8")
