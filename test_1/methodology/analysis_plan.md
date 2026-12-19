# Analysis plan

## Primary outputs
1. Dataset coverage and provenance report.
2. TF-IDF cosine-similarity pairs.
3. Human-coded category overlap.
4. Manually adjudicated claim-level corroboration and contradiction matrix.

## Feature schema
Use broad, non-operational categories:
- sensory_observation
- environmental_conditions
- communication_information
- help_and_assistance
- emotional_response
- personal_impact
- uncertainty_or_memory_limit

Also record speaker role (witness/interviewer), first-hand vs hearsay, contemporaneous vs later recollection, uncertainty language, transcript completeness, source provenance, and possible shared-source dependence.

## Similarity
TF-IDF with unigrams and bigrams is a transparent lexical baseline. Cosine similarity ranges from 0 to 1. Do not apply universal cutoffs as factual labels. Review top-ranked pairs and a random sample of low-ranked pairs. Compare lexical results with category overlap and original sources.

## Coincidence and base-rate analysis
Do not report a "probability of coincidence" from cosine similarity. A defensible null model requires:
- a defined population and sampling process;
- pre-specified features, not features selected after seeing matches;
- estimated prevalence/base rates for each feature;
- correction for multiple comparisons across 4,950 pairs in a 100-account dataset;
- dependence adjustment for shared interviews, prompts, groups, and media exposure;
- sensitivity analysis under alternative coding decisions.

## Contradictions
Contradictions are claim-level, not whole-interview labels. Two statements conflict only if they refer to the same proposition, context, and relevant scope. Apparent conflicts may reflect different vantage points, uncertainty, memory, editing, or different meanings. Human review is required.

## Reporting
For every finding, include account IDs, source links, short excerpts within applicable quotation limits, coding rationale, confidence, and alternative explanations. Never infer intent or coordination solely from similarity.
