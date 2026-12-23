"""Auto-complete with dynamic program method."""

import argparse
from pathlib import Path
from time import perf_counter
from local_dictionary_utils import filter_candidates, load_extra_words
from zlib import error as ZlibError
from typing import List, Dict, Any
from json_utilities import load_words_from_json

__version__ = '1.3.0'


def create_parser() -> argparse.ArgumentParser:
    """Create parser that processes command-line parameters."""
    parser = argparse.ArgumentParser(
        prog='auto-complete',
        description="Auto-complete performed using dynamic program method with command line support.",
        epilog=f"auto-complete {__version__} (C) October 2026 Quimorax"
    )
    parser.add_argument('query', type=str, nargs='?', default="", help="Input word or prefix.")
    parser.add_argument("--min_similarity", type=float, default=0.5, help="Minimum similarity threshold (0.0 to 1.0).")
    parser.add_argument("--top-n", type=int, default=5, help="Number of suggestions to display.")
    parser.add_argument("--full", action="store_true", help="Always search both dictionaries.")

    parser.add_argument("--offline", "--no-cache", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--refresh", dest="full", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--verbose", action="store_true", help="Show sources and search time.")
    return parser


def find_longest_total_sequence(user_word: str, file_word: str) -> int:
    """Find the length of the longest common subsequence using dynamic programming."""
    m, n = len(file_word), len(user_word)
    if m == 0 or n == 0:
        return 0

    # matrix of size (m + 1) x (n + 1) to avoid negative index lookup
    matrix = [[0] * (n + 1) for _ in range(m + 1)]

    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if file_word[i - 1] == user_word[j - 1]:
                matrix[i][j] = matrix[i - 1][j - 1] + 1
            else:
                matrix[i][j] = max(matrix[i - 1][j], matrix[i][j - 1])

    return matrix[m][n]


def autocomplete(
        query: str,
        words: List[str],
        min_similarity: float = 0.5,
        top_n: int = 5
) -> List[Dict[str, Any]]:
    """Generates autocompletion suggestions using dynamic programming LCS."""
    normalized_query = query.strip().lower()
    if not normalized_query:
        return []

    q_len = len(normalized_query)
    results = []

    for word in words:
        normalized_word = word.strip().lower()
        if not normalized_word:
            continue

        is_exact_prefix = normalized_word.startswith(normalized_query)

        # Compare query with the prefix of target word of matching length
        target_prefix = normalized_word[:q_len]
        if is_exact_prefix:
            similarity = 1.0
        else:
            lcs_length = find_longest_total_sequence(normalized_query, target_prefix)
            similarity = lcs_length / max(q_len, len(target_prefix))

        if is_exact_prefix or similarity >= min_similarity:
            results.append({
                "word": normalized_word,
                "similarity": round(similarity, 4),
                "is_exact_prefix": is_exact_prefix,
                "_len_penalty": -abs(len(normalized_word) - q_len)
            })

    # Sort by exact prefix, similarity, and length
    results.sort(
        key=lambda x: (x["is_exact_prefix"], x["similarity"], x["_len_penalty"]),
        reverse=True
    )

    # Clean up internal key
    for res in results[:top_n]:
        res.pop("_len_penalty", None)

    return results[:top_n]


def search(query: str, words: List[str], min_similarity: float = 0.5,
           top_n: int = 5, full: bool = False, verbose: bool = False) -> List[Dict[str, Any]]:
    """Try frequent words first, then expand the search if necessary."""
    query = query.strip().lower()
    if not query:
        return []

    prefixes = [word for word in words if word.startswith(query)]
    if verbose:
        print(f"Common dictionary: {len(words)} words, {len(prefixes)} exact prefixes")
    if len(prefixes) >= top_n and not full:
        return autocomplete(query, prefixes, min_similarity, top_n)

    try:
        extra = load_extra_words()
    except (OSError, EOFError, ZlibError, UnicodeError):
        print("Warning: extended dictionary unavailable. Using common words only.")
        extra = []

    common_words = words
    words = list(dict.fromkeys(words + extra))
    prefixes = [word for word in words if word.startswith(query)]
    if len(prefixes) >= top_n or min_similarity == 1:
        candidates = prefixes
    else:
        common = filter_candidates(query, common_words, min_similarity)
        best = autocomplete(query, common, min_similarity, top_n)
        cutoff = min_similarity
        if len(best) == top_n:
            cutoff = max(cutoff, best[-1]["similarity"] - 0.0001)
        candidates = filter_candidates(query, words, cutoff)
    if verbose:
        print(f"Combined dictionary: {len(words)} words, {len(candidates)} candidates")
    return autocomplete(query, candidates, min_similarity, top_n)


def main() -> None:
    parser = create_parser()
    args = parser.parse_args()

    query = args.query.strip().lower()
    if not query:
        parser.error("please specify a query for autocompletion")
    if args.top_n < 1 or not 0 <= args.min_similarity <= 1:
        parser.error("top-n must be positive and min_similarity must be between 0 and 1")

    start = perf_counter()
    try:
        words = load_words_from_json(str(Path(__file__).with_name("words.json")))
    except (OSError, ValueError):
        print("Warning: could not load words.json.")
        words = []

    suggestions = search(query, words, args.min_similarity, args.top_n, args.full, args.verbose)
    if args.verbose:
        print(f"Search time: {perf_counter() - start:.3f} s")

    print(f"\nQuery: '{query}' (minimum similarity: {args.min_similarity})")
    print("-" * 50)
    if not suggestions:
        print("No suggestions found.")
        return

    print(f"{'#':<3} | {'Word':<20} | {'Similarity':<10} | {'Exact Prefix'}")
    print("-" * 50)
    for i, res in enumerate(suggestions, 1):
        flag = "Yes" if res["is_exact_prefix"] else "No"
        print(f"{i:<3} | {res['word']:<20} | {res['similarity']:<10} | {flag}")


if __name__ == "__main__":
    main()
