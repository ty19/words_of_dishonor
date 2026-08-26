from pathlib import Path

import pytest

from words_of_dishonor.dictionary import WordDictionary


def write_words(path: Path, contents: str) -> Path:
    path.write_text(contents, encoding="utf-8")
    return path


def test_load_normalizes_and_queries_words(tmp_path):
    path = write_words(tmp_path / "words.txt", "cat\n\nEIGHTIES\r\ndog\n")

    dictionary = WordDictionary.load(path)

    assert dictionary.words == ("CAT", "EIGHTIES", "DOG")
    assert dictionary.words_of_length(3) == ("CAT", "DOG")


@pytest.mark.parametrize("contents", ["VALID\nNOT-A-WORD\n", "WORD\nword\n"])
def test_load_rejects_invalid_or_duplicate_entries(tmp_path, contents):
    path = write_words(tmp_path / "words.txt", contents)

    with pytest.raises(ValueError):
        WordDictionary.load(path)


def test_words_of_length_requires_positive_integer():
    dictionary = WordDictionary(("WORD",))

    with pytest.raises(ValueError):
        dictionary.words_of_length(0)


def test_load_rejects_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        WordDictionary.load(tmp_path / "missing.txt")
