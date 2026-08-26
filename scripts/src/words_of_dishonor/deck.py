"""Determine whether words are possible under deck and hand constraints."""

from __future__ import annotations

from collections import Counter

from .config import DeckConfig, HandConfig


def minimum_wildcards(word: str, deck: DeckConfig) -> int:
    """Return the substitutions required beyond the deck's letter inventory."""
    normalized = word.upper()
    unknown = set(normalized) - set(deck.counts)
    if unknown:
        raise ValueError(
            f"word contains unconfigured letters: {''.join(sorted(unknown))}"
        )
    used = Counter(normalized)
    return sum(max(0, amount - deck.counts[letter]) for letter, amount in used.items())


def is_constructible(word: str, deck: DeckConfig, hand: HandConfig) -> bool:
    """Return whether an ideal hand could construct the given word."""
    if len(word) > hand.dealt_cards + hand.default_wilds:
        return False
    available_wilds = hand.default_wilds + min(deck.wilds, hand.dealt_cards)
    return minimum_wildcards(word, deck) <= min(len(word), available_wilds)
