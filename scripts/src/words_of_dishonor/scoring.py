"""Word-scoring functions."""

from __future__ import annotations

from collections.abc import Mapping

from .config import ScoringConfig


def score_word(
    word: str, letter_values: Mapping[str, int], rules: ScoringConfig
) -> int:
    """Score a represented word without reducing values for wildcard substitutions."""
    normalized = word.upper()
    unknown = set(normalized) - set(letter_values)
    if unknown:
        raise ValueError(f"word contains unscored letters: {''.join(sorted(unknown))}")
    return len(normalized) * rules.length_points_per_letter + sum(
        letter_values[letter] for letter in normalized
    )
