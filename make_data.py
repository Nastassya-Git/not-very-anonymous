"""Builds two fake datasets. No real person is involved.

1. data/hospital_release.csv  — a lightly "anonymised" medical release. Names are
   removed and the birth date is reduced to birth YEAR, but birth year, gender and
   ZIP are kept. These three are the quasi-identifiers.
2. data/voter_list.csv        — a public list that DOES have names and full dates,
   from which birth year, gender and ZIP can be read.

The attacker links them to put names back onto the medical records.
Run: python make_data.py
"""
import csv
import random
from pathlib import Path

HERE = Path(__file__).parent
DATA = HERE / "data"

FIRST = ["Dana", "Omar", "Lina", "Sam", "Rita", "Leo", "Maya", "Noah", "Zara", "Adam",
         "Nour", "Ivan", "Sara", "Karim", "Hana", "Yusuf", "Mila", "Tariq", "Eva", "Ali"]
LAST = ["Khan", "Said", "Roy", "Haddad", "Cruz", "Meyer", "Nasser", "Ford", "Aziz", "Lund",
        "Hassan", "Petit", "Shah", "Abbas", "Reed", "Darwish", "Novak", "Fahmy", "Costa", "Rahimi"]
CONDITIONS = ["Diabetes", "Asthma", "Depression", "High blood pressure", "Migraine",
              "Anxiety", "Back pain", "Allergy"]
ZIPS = [f"0{z}" for z in range(1101, 1141)]  # 10 nearby postcodes


def random_dob(rng):
    return f"{rng.randint(1955, 2004):04d}-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d}"


def build(seed=42, patients=1200):
    rng = random.Random(seed)
    everyone = []
    for _ in range(patients):
        dob = random_dob(rng)
        everyone.append({
            "first": rng.choice(FIRST), "last": rng.choice(LAST),
            "dob": dob, "birth_year": dob[:4],
            "gender": rng.choice(["F", "M"]), "zip": rng.choice(ZIPS),
            "condition": rng.choice(CONDITIONS),
        })

    DATA.mkdir(exist_ok=True)
    with open(DATA / "hospital_release.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, ["birth_year", "gender", "zip", "condition"])
        writer.writeheader()
        for p in everyone:
            writer.writerow({k: p[k] for k in ["birth_year", "gender", "zip", "condition"]})

    # Public voter list: the patients plus extra non-patients, with full dates and names.
    extra = []
    for _ in range(400):
        dob = random_dob(rng)
        extra.append({"first": rng.choice(FIRST), "last": rng.choice(LAST),
                      "dob": dob, "gender": rng.choice(["F", "M"]), "zip": rng.choice(ZIPS)})
    voters = everyone + extra
    rng.shuffle(voters)
    with open(DATA / "voter_list.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, ["first", "last", "dob", "gender", "zip"])
        writer.writeheader()
        for p in voters:
            writer.writerow({k: p[k] for k in ["first", "last", "dob", "gender", "zip"]})

    print(f"hospital_release.csv: {len(everyone)} patients (no names, birth year only)")
    print(f"voter_list.csv:       {len(voters)} people (with names and full dates)")


if __name__ == "__main__":
    build()
