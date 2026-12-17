"""Tests the attack and the k-anonymity fix, using the synthetic data."""
from pathlib import Path

from anonymize import make_k_anonymous
from reidentify import attack

HERE = Path(__file__).parent.parent
ORIGINAL = HERE / "data" / "hospital_release.csv"


def unique_count(release_path):
    _, unique, _, _ = attack(release_path)
    return len(unique)


def test_original_release_leaks_identities():
    """The problem is real: many patients can be uniquely named."""
    assert unique_count(ORIGINAL) > 100


def test_k_anonymity_stops_unique_identification():
    out = make_k_anonymous(5, quiet=True)
    assert unique_count(out) == 0


def test_higher_k_suppresses_more_rows():
    """More privacy costs more data: k=10 drops more rows than k=2."""
    from reidentify import read
    small = len(read(make_k_anonymous(2, quiet=True)))
    large = len(read(make_k_anonymous(10, quiet=True)))
    assert large < small
