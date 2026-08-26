#!/usr/bin/env python3
"""Recommend an all-cards bonus from average dictionary-word scores."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import click

from words_of_dishonor.analysis import summarize_scores
from words_of_dishonor.config import DeckConfig, LetterConfig, load_config
from words_of_dishonor.deck import is_constructible
from words_of_dishonor.dictionary import WordDictionary
from words_of_dishonor.scoring import score_word

DEFAULT_CONFIG = Path(__file__).resolve().parent / "config" / "game.json"


class LetterAssignment(click.ParamType):
    """A Click parameter type for LETTER=INTEGER overrides."""

    name = "LETTER=INTEGER"

    def convert(self, value, param, ctx):
        if isinstance(value, tuple):
            return value
        try:
            letter, raw_number = value.split("=", maxsplit=1)
            number = int(raw_number)
        except (AttributeError, ValueError):
            self.fail("expected LETTER=INTEGER", param, ctx)
        letter = letter.upper()
        if len(letter) != 1 or not letter.isascii() or not letter.isalpha():
            self.fail("letter must be one A-Z character", param, ctx)
        if number < 0:
            self.fail("integer must be nonnegative", param, ctx)
        return letter, number


LETTER_ASSIGNMENT = LetterAssignment()


def apply_overrides(
    config,
    *,
    dictionary_path,
    word_length,
    dealt_cards,
    default_wilds,
    deck_wilds,
    letter_counts,
    letter_values,
):
    count_overrides = dict(letter_counts)
    value_overrides = dict(letter_values)
    letters = tuple(
        LetterConfig(
            letter=item.letter,
            count=count_overrides.get(item.letter, item.count),
            value=value_overrides.get(item.letter, item.value),
        )
        for item in config.deck.letters
    )

    return replace(
        config,
        dictionary_path=(
            dictionary_path.expanduser().resolve()
            if dictionary_path
            else config.dictionary_path
        ),
        analysis=replace(
            config.analysis,
            word_length=(
                word_length if word_length is not None else config.analysis.word_length
            ),
        ),
        hand=replace(
            config.hand,
            dealt_cards=(
                dealt_cards if dealt_cards is not None else config.hand.dealt_cards
            ),
            default_wilds=(
                default_wilds
                if default_wilds is not None
                else config.hand.default_wilds
            ),
        ),
        deck=DeckConfig(
            letters=letters,
            wilds=deck_wilds if deck_wilds is not None else config.deck.wilds,
        ),
    )


def calculate(config_path: Path, **overrides) -> str:
    config = apply_overrides(load_config(config_path), **overrides)
    dictionary = WordDictionary.load(config.dictionary_path)
    candidates = dictionary.words_of_length(config.analysis.word_length)
    included = tuple(
        word for word in candidates if is_constructible(word, config.deck, config.hand)
    )
    summary = summarize_scores(
        included,
        lambda word: score_word(word, config.deck.values, config.scoring),
    )
    return "\n".join(
        (
            f"Candidate words: {len(candidates)}",
            f"Constructible words: {summary.word_count}",
            f"Excluded words: {len(candidates) - summary.word_count}",
            f"Total score: {summary.total_score}",
            (
                f"Average score: {float(summary.mean_score):.9f} "
                f"({summary.mean_score})"
            ),
            f"Recommended bonus: {summary.recommended_points} points",
        )
    )


@click.command(context_settings={"show_default": True})
@click.option(
    "--config",
    "config_path",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    default=DEFAULT_CONFIG,
    help="Game configuration to load.",
)
@click.option(
    "--dictionary",
    "dictionary_path",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    help="Override the configured dictionary.",
)
@click.option("--word-length", type=click.IntRange(min=1))
@click.option("--dealt-cards", type=click.IntRange(min=0))
@click.option("--default-wilds", type=click.IntRange(min=0))
@click.option("--deck-wilds", type=click.IntRange(min=0))
@click.option(
    "--letter-count",
    "letter_counts",
    type=LETTER_ASSIGNMENT,
    multiple=True,
    metavar="LETTER=COUNT",
)
@click.option(
    "--letter-value",
    "letter_values",
    type=LETTER_ASSIGNMENT,
    multiple=True,
    metavar="LETTER=VALUE",
)
def main(config_path: Path, **overrides) -> None:
    """Calculate an average score and recommended all-cards bonus."""
    try:
        click.echo(calculate(config_path, **overrides))
    except (OSError, ValueError) as error:
        raise click.ClickException(str(error)) from error


if __name__ == "__main__":
    main()
