import subprocess
import sys
from pathlib import Path

import pytest

from words_of_dishonor.analysis import summarize_scores
from words_of_dishonor.config import load_config
from words_of_dishonor.deck import is_constructible
from words_of_dishonor.dictionary import WordDictionary
from words_of_dishonor.scoring import score_word

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "scripts" / "config" / "game.json"


def test_current_dictionary_produces_expected_recommendation():
    config = load_config(CONFIG)
    words = WordDictionary.load(config.dictionary_path).words_of_length(
        config.analysis.word_length
    )
    constructible = [
        word for word in words if is_constructible(word, config.deck, config.hand)
    ]
    summary = summarize_scores(
        constructible,
        lambda word: score_word(word, config.deck.values, config.scoring),
    )

    assert len(words) == 29_766
    assert len(constructible) == 29_766
    assert summary.total_score == 535_947
    assert float(summary.mean_score) == pytest.approx(18.005341664987)
    assert summary.recommended_points == 18


def test_cli_reports_results_and_accepts_overrides():
    result = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "bonus_points.py"),
            "--letter-value",
            "Q=4",
        ],
        check=True,
        capture_output=True,
        text=True,
    )

    assert "Candidate words: 29766" in result.stdout
    assert "Constructible words: 29766" in result.stdout
    assert "Recommended bonus: 18 points" in result.stdout
