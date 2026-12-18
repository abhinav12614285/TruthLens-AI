import pandas as pd
import pytest

from member1_data_testing.scripts.compare_system_runs import compare


def test_compare_requires_matching_claims_and_counts_transitions():
    before = pd.DataFrame([{"claim_id": "1", "text": "Example", "label": "0",
                            "outcome": "abstained"}])
    after = before.copy()
    after.loc[0, "outcome"] = "correct"
    assert compare(before, after)["transitions"] == [
        {"before": "abstained", "after": "correct", "count": 1}
    ]
    after.loc[0, "text"] = "Different claim"
    with pytest.raises(ValueError, match="datasets differ"):
        compare(before, after)
