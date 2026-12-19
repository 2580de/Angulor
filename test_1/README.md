# 9/11 TV Witness Analysis Lab — test_1

A reproducible research starter kit for collecting and comparing up to 100 publicly available television interview accounts concerning September 11, 2001.

## Research limits
- This repository does **not** contain 100 verified interviews. The CSV files are empty templates until sources are collected and checked.
- Each account must have a traceable source URL and human-reviewed provenance.
- Text similarity is a screening signal; it is not evidence of truth, coordination, deception, or coincidence.
- Separate witness answers from interviewer prompts. Record editing, transcript completeness, hearsay, uncertainty, and possible shared-source dependence.
- Do not collect unnecessary personal data or encode operationally sensitive details.

## Data collection
1. Locate a television interview in a broadcaster archive or a reputable preservation archive.
2. Confirm the speaker is a witness or directly affected participant, not an anchor, reporter narration, or studio commentator.
3. Assign one unique ID, A001–A100, per distinct interviewee.
4. Record broadcaster, programme, dates where known, source URL, transcript status, and provenance notes.
5. Preserve the source wording. Mark inaudible or edited sections; do not silently reconstruct them.
6. Keep interviewer questions separate from witness answers. Only witness speech enters the primary text comparison.
7. Code broad observation categories and corroboration status only after reviewing the original source.

### Suggested starting archives
- Vanderbilt Television News Archive: https://tvnews.library.vanderbilt.edu/
- Vanderbilt guide to its 9/11 television holdings: https://blog.tvnews.vanderbilt.edu/about-the-archive-twenty-five-years-later-the-ongoing-work-of-preserving-9-11-television-news-coverage/
- ABC7/WABC day-of-air coverage index: https://abc7ny.com/post/eyewitness-news-september-11th-anniversary-coverage-day-air-coverage/217686/
- Media Burn Archive WPIX street-interview footage: https://mediaburn.org/videos/wpix-digital-1-91101/
- Understanding 9/11 TV News Archive: https://archive.org/details/911

Availability and transcript access vary. A broadcast segment may contain multiple speakers; create one account per distinct interviewee, not per video.

## Install
Python 3.10+ recommended.

```bash
python -m venv .venv
source .venv/bin/activate       # Termux/Linux
# .venv\\Scripts\\activate    # Windows
pip install -r requirements.txt
```

## Run
From the `test_1` directory:

```bash
python main.py
python -m unittest discover -s tests -v
```

Input files:
- `data/accounts.csv`: one row per interviewee.
- `data/observations.csv`: one row per independently coded observation/claim.

Both CSV files start with headers only. The analysis safely reports zero usable transcripts until verified source records are added.

## Analysis design
- TF-IDF unigrams/bigrams + cosine similarity for lexical screening.
- Jaccard overlap for human-coded broad categories.
- Dataset quality report and pairwise review queues.
- Contradictions require manual claim-level adjudication with context and source evidence.
- No automatic "coincidence probability" is produced. A defensible null model requires a defined sampling frame, base rates, dependence controls, and multiple-comparison correction.

## Output
Running `python main.py` creates:
- `outputs/dataset_quality_report.md`
- `outputs/text_similarity_pairs.csv`
- `outputs/tag_overlap_pairs.csv`

For 100 usable accounts, there are 4,950 unique account pairs. Scores do not establish why accounts resemble one another.
