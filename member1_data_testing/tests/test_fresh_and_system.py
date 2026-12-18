from pathlib import Path

import pandas as pd

from member1_data_testing.src.data.fresh_claims import (
    binary_rating, collect_candidates, validate_fresh_claims,
)
from member1_data_testing.src.data.system_evaluation import evaluate_system


def test_ratings_do_not_force_mixed_claims_to_binary():
    assert binary_rating("False") == "1"
    assert binary_rating("True") == "0"
    assert binary_rating("Mostly True") is None
    assert binary_rating("Half-True") is None


def test_collection_paginates_and_preserves_review_metadata():
    class Response:
        def __init__(self, body):
            self.body = body

        def raise_for_status(self):
            pass

        def json(self):
            return self.body

    calls = []

    def get(url, params, timeout):
        calls.append(params)
        n = len(calls)
        claim = {"text": f"Claim {n}", "claimReview": [{
            "url": f"https://example.org/{n}", "publisher": {"name": "Example"},
            "textualRating": "False" if n == 1 else "Half True",
        }]}
        return Response({"claims": [claim], **({"nextPageToken": "next"} if n == 1 else {})})

    result = collect_candidates("test", "example.org", limit=2, get=get)
    assert list(result.label) == ["1", ""]
    assert calls[1]["pageToken"] == "next"
    assert validate_fresh_claims(result, min_count=2)


def test_fresh_validation_checks_overlap(tmp_path: Path):
    row = {"claim_id": "FC-001", "text": "Example claim", "label": "0",
           "verdict": "supported", "source_url": "https://example.org/check",
           "fact_check_org": "Example", "collected_date": "2026-01-01"}
    training = tmp_path / "train.csv"
    pd.DataFrame([{"text": "example   claim"}]).to_csv(training, index=False)
    frame = pd.DataFrame([row])
    assert validate_fresh_claims(frame, 1) == []
    assert "overlaps" in validate_fresh_claims(frame, 1, (training,))[0]


def test_system_evaluation_separates_abstentions_and_failures():
    rows = [{"text": str(i), "label": "1"} for i in range(4)]
    responses = [
        {"status": "completed", "analysis": {"verdict": "contradicted"}},
        {"status": "completed", "analysis": {"verdict": "supported"}},
        {"status": "completed", "analysis": {"verdict": "unverified"}},
        {"status": "partial", "analysis": {"verdict": "supported"}},
    ]
    report, details = evaluate_system(rows, lambda text: responses[int(text)])
    assert report["counts"] == {"correct": 1, "incorrect": 1, "abstained": 1, "unavailable": 1}
    assert report["coverage"] == 0.5
    assert report["metrics_on_decided"]["accuracy"] == 0.5
    assert len(details) == 4
