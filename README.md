# Auto-Complete CLI

A command-line tool for English word completion with typo tolerance.
It uses the Longest Common Subsequence (LCS) algorithm to find and rank
suggestions from a dictionary of 100,000 English words.

Works entirely offline and requires only Python 3.8+.

## Usage

```bash
python main.py compuer
```

Example output:

```text
Query: 'compuer' (minimum similarity: 0.5)

#   Word                 Similarity   Exact Prefix
1   compute              0.8571       No
2   compere              0.8571       No
3   computer             0.8571       No
4   computed             0.8571       No
5   computes             0.8571       No
```

You can adjust the number of suggestions and the minimum similarity score:

```bash
python main.py compuer --top-n 10 --min_similarity 0.6
```

### Options

| Argument | Description | Default |
|---|---|---|
| `--top-n` | Maximum number of suggestions | 5 |
| `--min_similarity` | Minimum similarity score (0–1) | 0.5 |
| `--full` | Always search the entire dictionary | Off |
| `--verbose` | Display search statistics and execution time | Off |

## How it works

The dictionary is split into two parts to avoid unnecessary computation:

- `words.json` — the 5,000 most common English words.
- `extra_words.txt.gz` — 95,000 additional words, decompressed only when needed.

The program first searches for exact prefix matches in the smaller
dictionary. If there are not enough matches, it loads the extended
dictionary and performs a fuzzy search.

Before computing LCS, the program filters out candidates that cannot
reach the required similarity score.

Suggestions are ranked by:

1. Exact prefix match.
2. Similarity score calculated using LCS.
3. Smallest difference in word length.
4. Word frequency, if all other criteria are equal.

For example, the query `compuer` matches 6 out of 7 characters
in the prefix of `computer`, resulting in a similarity score of 0.8571.

## Testing

Install pytest and run the test suite:

```bash
python -m pip install pytest
python -m pytest -q
```
