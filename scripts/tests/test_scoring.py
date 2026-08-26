import pytest

from words_of_dishonor.config import ScoringConfig
from words_of_dishonor.scoring import score_word


def test_score_word_includes_length_and_every_value_tier():
    values = {"A": 1, "B": 2, "K": 3, "J": 4, "Q": 5}
    rules = ScoringConfig(length_points_per_letter=1)

    assert score_word("abkjq", values, rules) == 5 + 1 + 2 + 3 + 4 + 5


def test_score_word_supports_configurable_length_points_and_case():
    assert score_word("aaa", {"A": 2}, ScoringConfig(2)) == 12


def test_score_word_rejects_unknown_letters():
    with pytest.raises(ValueError, match="unscored"):
        score_word("AB", {"A": 1}, ScoringConfig(1))
