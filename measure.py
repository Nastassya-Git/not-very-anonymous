"""Builds the results table: how re-identification and data loss change with k.

Usage: python measure.py
"""
from pathlib import Path

from anonymize import make_k_anonymous
from reidentify import attack, read

HERE = Path(__file__).parent


def pct(n, total):
    return f"{100*n/total:.0f}%" if total else "-"


def rate(release_path):
    patients, unique, several, none = attack(release_path)
    total = len(patients)
    return total, len(unique), several


def main():
    original = HERE / "data" / "hospital_release.csv"
    raw_total = len(read(original))

    lines = ["# Results", "",
             "| Release | Rows kept | Uniquely re-identified | Narrowed to a small group |",
             "|---|---|---|---|"]
    total, unique, several = rate(original)
    lines.append(f"| Original (birth year, gender, ZIP) | {total}/{raw_total} "
                 f"| {unique} ({pct(unique,total)}) | {several} ({pct(several,total)}) |")

    for k in (2, 5, 10, 25):
        out = make_k_anonymous(k, quiet=True)
        total, unique, several = rate(out)
        kept = f"{total}/{raw_total} ({100*total/raw_total:.0f}%)"
        lines.append(f"| k-anonymity, k={k} | {kept} "
                     f"| {unique} ({pct(unique,total)}) | {several} ({pct(several,total)}) |")

    table = "\n".join(lines) + "\n"
    (HERE / "results.md").write_text(table, encoding="utf-8")
    print(table)


if __name__ == "__main__":
    main()
