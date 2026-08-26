"""Loading and validation for game-analysis configuration."""

from __future__ import annotations

import json
import string
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class LetterConfig:
    letter: str
    count: int
    value: int


@dataclass(frozen=True)
class DeckConfig:
    letters: tuple[LetterConfig, ...]
    wilds: int

    @property
    def counts(self) -> dict[str, int]:
        return {item.letter: item.count for item in self.letters}

    @property
    def values(self) -> dict[str, int]:
        return {item.letter: item.value for item in self.letters}


@dataclass(frozen=True)
class HandConfig:
    dealt_cards: int
    default_wilds: int


@dataclass(frozen=True)
class ScoringConfig:
    length_points_per_letter: int


@dataclass(frozen=True)
class AnalysisConfig:
    word_length: int


@dataclass(frozen=True)
class GameConfig:
    dictionary_path: Path
    analysis: AnalysisConfig
    hand: HandConfig
    deck: DeckConfig
    scoring: ScoringConfig


def _object(value: Any, name: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError(f"{name} must be a JSON object")
    return value


def _integer(value: Any, name: str, *, positive: bool = False) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} must be an integer")
    minimum = 1 if positive else 0
    if value < minimum:
        qualifier = "positive" if positive else "nonnegative"
        raise ValueError(f"{name} must be {qualifier}")
    return value


def load_config(path: str | Path) -> GameConfig:
    """Load and validate a game config, resolving its dictionary path locally."""
    config_path = Path(path).expanduser().resolve()
    with config_path.open(encoding="utf-8") as config_file:
        raw = _object(json.load(config_file), "configuration")

    dictionary = _object(raw.get("dictionary"), "dictionary")
    dictionary_value = dictionary.get("path")
    if not isinstance(dictionary_value, str) or not dictionary_value.strip():
        raise ValueError("dictionary.path must be a nonempty string")
    dictionary_path = Path(dictionary_value).expanduser()
    if not dictionary_path.is_absolute():
        dictionary_path = config_path.parent / dictionary_path
    dictionary_path = dictionary_path.resolve()

    analysis = _object(raw.get("analysis"), "analysis")
    hand = _object(raw.get("hand"), "hand")
    deck = _object(raw.get("deck"), "deck")
    scoring = _object(raw.get("scoring"), "scoring")

    word_length = _integer(
        analysis.get("word_length"), "analysis.word_length", positive=True
    )
    dealt_cards = _integer(hand.get("dealt_cards"), "hand.dealt_cards")
    default_wilds = _integer(hand.get("default_wilds"), "hand.default_wilds")
    deck_wilds = _integer(deck.get("wilds"), "deck.wilds")
    length_points = _integer(
        scoring.get("length_points_per_letter"),
        "scoring.length_points_per_letter",
    )

    raw_letters = deck.get("letters")
    if not isinstance(raw_letters, list):
        raise ValueError("deck.letters must be a JSON array")

    letters: list[LetterConfig] = []
    seen: set[str] = set()
    for index, raw_letter in enumerate(raw_letters):
        item = _object(raw_letter, f"deck.letters[{index}]")
        letter = item.get("letter")
        if (
            not isinstance(letter, str)
            or len(letter) != 1
            or letter not in string.ascii_uppercase
        ):
            raise ValueError(
                f"deck.letters[{index}].letter must be one uppercase A-Z letter"
            )
        if letter in seen:
            raise ValueError(f"duplicate letter configuration: {letter}")
        seen.add(letter)
        letters.append(
            LetterConfig(
                letter=letter,
                count=_integer(item.get("count"), f"count for {letter}"),
                value=_integer(item.get("value"), f"value for {letter}"),
            )
        )

    expected = set(string.ascii_uppercase)
    if seen != expected:
        missing = "".join(sorted(expected - seen))
        extra = "".join(sorted(seen - expected))
        details = []
        if missing:
            details.append(f"missing {missing}")
        if extra:
            details.append(f"unexpected {extra}")
        raise ValueError(
            "deck.letters must define A-Z exactly once (" + ", ".join(details) + ")"
        )

    return GameConfig(
        dictionary_path=dictionary_path,
        analysis=AnalysisConfig(word_length=word_length),
        hand=HandConfig(dealt_cards=dealt_cards, default_wilds=default_wilds),
        deck=DeckConfig(
            letters=tuple(sorted(letters, key=lambda item: item.letter)),
            wilds=deck_wilds,
        ),
        scoring=ScoringConfig(length_points_per_letter=length_points),
    )
