import json
from pathlib import Path

import pytest

from words_of_dishonor.config import load_config

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CONFIG = ROOT / "scripts" / "config" / "game.json"


def test_default_config_loads_complete_game_settings():
    config = load_config(DEFAULT_CONFIG)

    assert config.dictionary_path == ROOT / "resources" / "dictionary.txt"
    assert config.analysis.word_length == 8
    assert config.hand.dealt_cards == 7
    assert config.hand.default_wilds == 1
    assert config.deck.wilds == 2
    assert len(config.deck.letters) == 26
    assert config.deck.counts["W"] == 1
    assert config.deck.values["Q"] == 5


def test_dictionary_path_is_relative_to_config(tmp_path):
    raw = json.loads(DEFAULT_CONFIG.read_text(encoding="utf-8"))
    raw["dictionary"]["path"] = "words.txt"
    path = tmp_path / "game.json"
    path.write_text(json.dumps(raw), encoding="utf-8")

    assert load_config(path).dictionary_path == tmp_path / "words.txt"


def test_malformed_json_is_rejected(tmp_path):
    path = tmp_path / "game.json"
    path.write_text("{not valid JSON", encoding="utf-8")

    with pytest.raises(json.JSONDecodeError):
        load_config(path)


@pytest.mark.parametrize("mutation", ["missing", "duplicate", "negative"])
def test_invalid_letter_configuration_is_rejected(tmp_path, mutation):
    raw = json.loads(DEFAULT_CONFIG.read_text(encoding="utf-8"))
    if mutation == "missing":
        raw["deck"]["letters"].pop()
    elif mutation == "duplicate":
        raw["deck"]["letters"][-1]["letter"] = "A"
    else:
        raw["deck"]["letters"][0]["count"] = -1
    path = tmp_path / "game.json"
    path.write_text(json.dumps(raw), encoding="utf-8")

    with pytest.raises(ValueError):
        load_config(path)
