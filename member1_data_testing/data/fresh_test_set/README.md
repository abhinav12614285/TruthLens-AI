# Fresh test set

The goal is 100 recent English claims with traceable fact-check verdicts.
The template is empty until real claims have been collected and reviewed.
Keep the final set separate from training and tuning.

## Collect candidates

Enable the Google Fact Check Tools API in your own Google Cloud project and
set the `GOOGLE_FACT_CHECK_API_KEY` environment variable in your shell.
From the repository root, run

```powershell
python member1_data_testing/scripts/collect_fresh_claims.py --publisher politifact.com --limit 150 --max-age-days 365 --output temp/claim_candidates.csv
```

The API may return fewer candidates than requested. Repeat with another
publisher and a different output file as needed. The collector preserves the
original rating, review date and source URL. It maps only explicit true/false
ratings. Mixed or unfamiliar ratings have blank labels.

Review each claim against the linked article. Confirm the review date, meaning
and binary label. Exclude ambiguous claims and duplicates. Combine 100 reviewed
claims into a new CSV with the columns in `fresh_claims_template.csv`. Use
unique IDs, label 0 with supported or label 1 with contradicted. Additional
provenance columns may be retained.

## Validate and evaluate

```powershell
python member1_data_testing/scripts/validate_fresh_claims.py path/to/reviewed.csv
python member1_data_testing/scripts/evaluate_system.py path/to/reviewed.csv path/to/second_dataset.csv --output temp/evaluation_before
```

Start the app first and confirm both modules are available at /health.
The evaluator records per-claim outcomes and reports coverage, abstentions,
unavailable requests and metrics on decided claims. After fixes, use a new
output directory for the next run and compare reports.

```powershell
python member1_data_testing/scripts/compare_system_runs.py temp/evaluation_before/01_reviewed_outcomes.csv temp/evaluation_after/01_reviewed_outcomes.csv
```

The comparison checks that the claim rows match and counts changes in outcomes.
Outcome files include claim text and error types for review.

Exact overlap checks require the local prepared splits. They do not detect
paraphrases or shared events. If the fact-checker retrieves the same review
used for the label, disclose this when interpreting results.

API reference: https://developers.google.com/fact-check/tools/api/reference/rest/v1alpha1/claims/search
