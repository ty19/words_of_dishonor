"""Generic score aggregation used by analysis scripts."""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class ScoreSummary:
    word_count: int
    total_score: int
    mean_score: Fraction
    recommended_points: int


def summarize_scores(
    words: Iterable[str], scorer: Callable[[str], int]
) -> ScoreSummary:
    scores = [scorer(word) for word in words]
    if not scores:
        raise ValueError("cannot summarize an empty collection of words")
    total = sum(scores)
    mean = Fraction(total, len(scores))
    quotient, remainder = divmod(mean.numerator, mean.denominator)
    rounded = quotient + int(remainder * 2 >= mean.denominator)
    return ScoreSummary(
        word_count=len(scores),
        total_score=total,
        mean_score=mean,
        recommended_points=rounded,
    )
