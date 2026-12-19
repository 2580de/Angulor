import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def clean_text(text):
    text = str(text or "").lower()
    text = re.sub(r"\\[[^\\]]*(inaudible|cut|unclear)[^\\]]*\\]", " ", text)
    text = re.sub(r"https?://\\S+", " ", text)
    text = re.sub(r"\\s+", " ", text)
    return text.strip()


def pairwise_tfidf(accounts):
    usable = accounts[
        accounts["transcript_text"].fillna("").str.strip().ne("")
        & accounts["interviewer_prompt_separated"].fillna("no").str.lower().eq("yes")
        & accounts["transcript_status"].isin(["full", "partial"])
    ].copy()
    if len(usable) < 2:
        return usable, []
    texts = usable["transcript_text"].map(clean_text).tolist()
    vectorizer = TfidfVectorizer(
        stop_words="english", ngram_range=(1, 2),
        min_df=1, max_df=1.0, sublinear_tf=True
    )
    matrix = vectorizer.fit_transform(texts)
    sims = cosine_similarity(matrix)
    ids = usable["account_id"].tolist()
    results = []
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            results.append({
                "account_a": ids[i],
                "account_b": ids[j],
                "cosine_similarity": round(float(sims[i, j]), 4),
                "review_status": "manual_review_required"
            })
    return usable, sorted(results, key=lambda x: x["cosine_similarity"], reverse=True)


def tag_overlap(observations):
    """Jaccard overlap of broad human-coded categories per account pair."""
    by_account = observations.groupby("account_id")["category"].apply(
        lambda s: set(s.dropna().astype(str))
    ).to_dict()
    ids = sorted(by_account)
    pairs = []
    for i, account_a in enumerate(ids):
        for account_b in ids[i + 1:]:
            union = by_account[account_a] | by_account[account_b]
            inter = by_account[account_a] & by_account[account_b]
            score = len(inter) / len(union) if union else 0.0
            pairs.append({
                "account_a": account_a,
                "account_b": account_b,
                "tag_jaccard": round(score, 4)
            })
    return sorted(pairs, key=lambda x: x["tag_jaccard"], reverse=True)
