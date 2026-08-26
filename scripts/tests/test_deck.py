from dataclasses import replace

from words_of_dishonor.config import DeckConfig, HandConfig, LetterConfig
from words_of_dishonor.deck import is_constructible, minimum_wildcards


def deck_with_a_count(count):
    return DeckConfig(
        letters=(LetterConfig("A", count, 1), LetterConfig("B", 1, 2)),
        wilds=2,
    )


def test_minimum_wildcards_counts_inventory_shortfall():
    assert minimum_wildcards("AAAAB", deck_with_a_count(2)) == 2


def test_constructibility_uses_default_and_draw_deck_wilds():
    hand = HandConfig(dealt_cards=4, default_wilds=1)
    deck = deck_with_a_count(2)

    assert is_constructible("AAAAB", deck, hand)
    assert not is_constructible("AAAAA", replace(deck, wilds=1), hand)


def test_constructibility_respects_hand_size():
    assert not is_constructible(
        "AAAAAA", deck_with_a_count(6), HandConfig(dealt_cards=4, default_wilds=1)
    )
