import gzip
from pathlib import Path
import pytest
import local_dictionary_utils
import main


def test_vocabulary():
    common = main.load_words_from_json(str(Path(main.__file__).with_name("words.json")))
    extra = main.load_extra_words()
    assert len(common) == 5000
    assert len(extra) == 95000
    assert len(set(common + extra)) == 100000


def test_fast_path(monkeypatch):
    monkeypatch.setattr(main, "load_extra_words", lambda: pytest.fail("Unexpected file read"))
    assert main.search(" CA ", ["cat", "car"], top_n=1)[0]["word"] == "cat"


@pytest.mark.parametrize("query,threshold,n", [
    ("ca", 0.5, 2), ("caa", 0.5, 2), ("cart", 0.75, 4), ("cr", 0, 20),
    ("x", 1, 1), ("cat", 1, 5), ("caaa", 0.5, 1), ("rta", 0.66, 2)
])
def test_same_as_full_scan(monkeypatch, query, threshold, n):
    common = ["carry", "carpet", "carrot", "cot", "cat"]
    extra = ["cat", "card", "ca", "carta", "cart", "cattle", "aar", "rca"]
    monkeypatch.setattr(main, "load_extra_words", lambda: extra)
    expected = main.autocomplete(query, list(dict.fromkeys(common + extra)), threshold, n)
    assert main.search(query, common, threshold, n, full=True) == expected


def test_invalid_file(tmp_path, monkeypatch):
    path = tmp_path / "extra.gz"
    monkeypatch.setattr(local_dictionary_utils, "EXTRA_FILE", path)
    for data in [b"invalid", gzip.compress(b"test")[:-4]]:
        path.write_bytes(data)
        assert main.search("cat", ["cat"])[0]["word"] == "cat"


def test_extended_only():
    assert main.search("algorithmic", [], top_n=1)[0]["word"] == "algorithmic"
