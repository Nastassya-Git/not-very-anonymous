"""The fix: make a safer release using k-anonymity.

k-anonymity means every combination of quasi-identifiers is shared by at least k
people, so no single person stands out. We do it in two steps:

1. Generalise: make the details less exact.
     birth year 1987 -> a 10-year band "1980-1989"
     ZIP 01123       -> the wider area "011xx"
2. Suppress: if a group is still smaller than k, drop those rows entirely.

Run: python anonymize.py 5      (5 means k=5)
"""
import csv
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).parent
DATA = HERE / "data"
QUASI = ("birth_year", "gender", "zip")


def band(year):
    start = (int(year) // 5) * 5
    return f"{start}-{start + 4}"


def generalise(row):
    new = dict(row)
    new["birth_year"] = band(row["birth_year"])
    new["zip"] = row["zip"][:4] + "x"  # drop only the last digit
    return new


def make_k_anonymous(k, quiet=False):
    with open(DATA / "hospital_release.csv", newline="", encoding="utf-8") as f:
        patients = [generalise(row) for row in csv.DictReader(f)]

    counts = Counter(tuple(p[q] for q in QUASI) for p in patients)
    kept = [p for p in patients if counts[tuple(p[q] for q in QUASI)] >= k]
    dropped = len(patients) - len(kept)

    out = DATA / f"hospital_release_k{k}.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, ["birth_year", "gender", "zip", "condition"])
        writer.writeheader()
        writer.writerows(kept)
    if not quiet:
        print(f"k={k}: kept {len(kept)} rows, suppressed {dropped} that were too rare")
        print(f"Saved {out.name}")
    return out


if __name__ == "__main__":
    k = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    make_k_anonymous(k)
