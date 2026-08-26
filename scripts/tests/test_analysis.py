from fractions import Fraction

import pytest

from words_of_dishonor.analysis import summarize_scores


@pytest.mark.parametrize(
    ("scores", "expected"),
    [([1, 2], 2), ([1, 3], 2), ([1, 1, 2], 1)],
)
def test_summarize_scores_uses_half_up_rounding(scores, expected):
    summary = summarize_scores((str(score) for score in scores), int)

    assert summary.total_score == sum(scores)
    assert summary.mean_score == Fraction(sum(scores), len(scores))
    assert summary.recommended_points == expected


def test_summarize_scores_rejects_empty_input():
    with pytest.raises(ValueError, match="empty"):
        summarize_scores((), len)
