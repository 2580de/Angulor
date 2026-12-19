# Data dictionary

## accounts.csv
One row per distinct interviewee. `transcript_status` must be one of:
`full`, `partial`, `summary_only`, `not_available`.

`transcript_text` contains witness answers only. If interviewer questions cannot be separated reliably, set `interviewer_prompt_separated` to `no`; that record is excluded from the primary similarity run.

Every account row requires a source URL. Keep the CSV header-only until a verified source is ready to enter.

## observations.csv
Use broad categories such as:
- `sensory_observation`
- `environmental_conditions`
- `communication_information`
- `help_and_assistance`
- `emotional_response`
- `personal_impact`
- `uncertainty_or_memory_limit`

`confidence` is the researcher's coding confidence (low/medium/high), not the truth probability of a claim.

`corroboration_status` values:
`not_assessed`, `independently_supported`, `partially_supported`,
`conflicting_evidence`, `single_account`, `not_verifiable`.

Do not label accounts independent when they repeat a shared broadcast, interviewer prompt, or another person's account without an independent basis.
