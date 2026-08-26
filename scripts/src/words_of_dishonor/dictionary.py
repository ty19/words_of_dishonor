"""Loading, validating, and querying word-list files."""

from __future__ import annotations

import string
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class WordDictionary:
    words: tuple[str, ...]

    @classmethod
    def load(cls, path: str | Path) -> WordDictionary:
        words: list[str] = []
        seen: set[str] = set()
        with Path(path).expanduser().open(encoding="utf-8") as word_file:
            for line_number, line in enumerate(word_file, start=1):
                word = line.strip().upper()
                if not word:
                    continue
                if any(letter not in string.ascii_uppercase for letter in word):
                    raise ValueError(
                        f"invalid dictionary entry on line {line_number}: {word!r}"
                    )
                if word in seen:
                    raise ValueError(
                        f"duplicate dictionary entry on line {line_number}: {word}"
                    )
                seen.add(word)
                words.append(word)
        return cls(words=tuple(words))

    def words_of_length(self, length: int) -> tuple[str, ...]:
        if isinstance(length, bool) or not isinstance(length, int) or length <= 0:
            raise ValueError("word length must be a positive integer")
        return tuple(word for word in self.words if len(word) == length)
