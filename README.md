# Auto-Complete CLI

Offline English word suggestions in Python 3.8+. No network, database,
API key or third-party packages are needed to run it.

## Usage

Extract the ZIP, open a terminal in this directory and run:

```bash
python main.py cat
python main.py compuer --top-n 5 --min_similarity 0.5 --verbose
python main.py cat --full
```

On Windows, you can also use `py` instead of `python`.

- `--top-n` sets the result limit (default 5).
- `--min_similarity` sets the minimum score from 0 to 1 (default 0.5).
- `--full` includes the extended vocabulary even for frequent prefixes.
- `--verbose` shows dictionary sizes, candidate counts and elapsed search time.

The old --offline and --no-cache flags are accepted but unnecessary.
--refresh now acts as --full. Version 1.2 never reads the old SQLite cache.

## Search

1. Read the 5,000 most frequent entries in words.json. If enough start with
   the query, rank just those. This favors common words. Use --full if a
   shorter, rarer completion should also compete.
2. Otherwise read another 95,000 entries from extra_words.txt.gz in memory.
   Keep the file compressed on disk. A missing or unreadable file triggers
   a warning and the other dictionary remains usable.
3. If exact prefixes cannot fill the list, count how many characters in
   each candidate prefix occur in the query. This gives an upper bound on
   the longest common subsequence (LCS). The Nth common result can raise
   the cutoff. Keep possible ties, including ties after score rounding.
4. Use the original dynamic programming algorithm to compare the query
   with the same-length prefix of each remaining word. Rank by exact
   prefix, LCS similarity and smallest length difference. Frequency order
   breaks any remaining ties. The score measures spelling, not meaning.

## Vocabulary

The two files form one frequency-ordered list. Source: Robyn Speer,
[wordfreq 3.1.1](https://pypi.org/project/wordfreq/3.1.1/), English.
Selected the first 100,000 lowercase ASCII words with optional internal
apostrophes, excluding single letters other than a and i. Names, slang
and inflected forms are included. The data is distributed under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
See DATA_CREDITS.md for source acknowledgements.

## Tests

```bash
python -m pip install pytest
python -m pytest -q
```
