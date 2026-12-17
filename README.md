# Not Very Anonymous

![tests](https://github.com/Nastassya-Git/not-very-anonymous/actions/workflows/tests.yml/badge.svg)

> Every record is invented. No real person's data is used.

A hospital removes patients' names before sharing their records, and believes the data is now anonymous. This project shows it is not: by linking the release to a public list, **65% of patients can be named**, along with their private medical condition. It then applies k-anonymity and brings that to **0%**.

## Results

| Release | Rows kept | Uniquely named | Narrowed to a small group |
|---|---|---|---|
| Original | 1200/1200 | **65%** | 35% |
| k-anonymity, k=2 | 100% | 0% | 100% |
| k-anonymity, k=5 | 97% | 0% | 100% |
| k-anonymity, k=10 | 91% | 0% | 100% |
| k-anonymity, k=25 | 0% | - | - |

![k-anonymity stops the attack](images/kanonymity-stops-attack.png)

## The idea

The hospital release has no names, but keeps **birth year, gender and postcode**. These are *quasi-identifiers*: not a name, but together they point to one person. A public voter list has the same three details **and** names. Matching the two puts the names back.

## The fix: k-anonymity

Make every person look like at least **k** others:

- **Generalise:** `1987` becomes the band `1985-1989`; postcode `01123` becomes `0112x`.
- **Suppress:** if a group is still smaller than k, drop those rows.

## The trade-off

Stronger privacy costs data. At **k=5**, nobody can be uniquely named and 97% of the data is kept. At **k=25**, protecting everyone that well means every row is dropped and the data becomes useless. A good release picks a k that protects people and stays useful.

## Run it

```
pip install -r requirements.txt
python make_data.py
python reidentify.py data/hospital_release.csv
python anonymize.py 5
python measure.py
python -m pytest
```

## What I learned

- Removing names is not enough, because other details like birth year, gender and postcode can still point to one person when matched with another dataset.
- Protecting privacy means giving something up, because the safer you make the data, the less detailed and less useful it becomes. The goal is a balance between the two.

Full details are in [REPORT.md](REPORT.md).
