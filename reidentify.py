"""The attack: link the "anonymised" medical records to the named voter list.

A patient is identified by (birth year, gender, ZIP). If exactly ONE person in the
voter list has that combination, we learn their name AND their medical condition.

Usage: python reidentify.py data/hospital_release.csv
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

QUASI = ("birth_year", "gender", "zip")
HERE = Path(__file__).parent


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def band(year):
    start = (int(year) // 5) * 5
    return f"{start}-{start + 4}"


def voter_key(voter, generalised):
    """Build the voter's quasi-identifier at the same detail level as the release."""
    year, zip_ = voter["dob"][:4], voter["zip"]
    if generalised:
        year, zip_ = band(year), zip_[:4] + "x"
    return (year, voter["gender"], zip_)


def patient_key(patient):
    return tuple(patient[field] for field in QUASI)


def attack(release_path):
    patients = read(release_path)
    voters = read(HERE / "data" / "voter_list.csv")
    # If the release was generalised (birth_year looks like "1980-1989"), match at that level.
    generalised = bool(patients) and "-" in patients[0]["birth_year"]
    voters_by_key = defaultdict(list)
    for voter in voters:
        voters_by_key[voter_key(voter, generalised)].append(voter)

    unique, several, none = [], 0, 0
    for patient in patients:
        matches = voters_by_key.get(patient_key(patient), [])
        if len(matches) == 1:
            unique.append((matches[0], patient))
        elif len(matches) > 1:
            several += 1
        else:
            none += 1
    return patients, unique, several, none


def report(release_path):
    patients, unique, several, none = attack(release_path)
    total = len(patients)
    print(f"\nPatients in the release: {total}")
    print(f"  uniquely identified:    {len(unique):4}  ({100*len(unique)/total:.0f}%)")
    print(f"  matched several people: {several:4}  ({100*several/total:.0f}%)")
    print(f"  no match:               {none:4}  ({100*none/total:.0f}%)")
    if unique:
        print("\nExamples re-identified (name -> secret condition):")
        for voter, patient in unique[:5]:
            print(f"  {voter['first']} {voter['last']}  ->  {patient['condition']}")


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else HERE / "data" / "hospital_release.csv"
    report(path)
