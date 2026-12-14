from member1_data_testing.src.data.clean import clean_text, strip_publisher_clues


def test_strips_reuters_dateline():
    raw = "WASHINGTON (Reuters) - Officials said the budget vote will take place on Tuesday."
    cleaned = clean_text(raw)
    assert "Reuters" not in cleaned
    assert "Officials said" in cleaned


def test_publisher_clues_removed():
    text = "PTI reported that ANI and the Associated Press covered the briefing."
    cleaned = strip_publisher_clues(text)
    assert "PTI" not in cleaned
    assert "ANI" not in cleaned
    assert "Associated Press" not in cleaned
