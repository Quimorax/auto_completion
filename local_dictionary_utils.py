"""Read the extended offline dictionary and skip impossible matches."""

import gzip
from pathlib import Path
from typing import List


EXTRA_FILE = Path(__file__).with_name("extra_words.txt.gz")


def load_extra_words() -> List[str]:
    """Decompress the extra vocabulary in memory only when needed."""
    with gzip.open(EXTRA_FILE, "rt", encoding="utf-8") as file:
        return file.read().splitlines()


def filter_candidates(query: str, words: List[str], min_similarity: float) -> List[str]:
    """Keep every word whose prefix could reach the required LCS score."""
    letters = set(query)
    size = len(query)
    candidates = []
    for word in words:
        prefix = word[:size]
        possible = sum(char in letters for char in prefix)
        if possible / size >= min_similarity:
            candidates.append(word)
    return candidates
