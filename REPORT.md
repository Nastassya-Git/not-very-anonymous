# Privacy Report: Not Very Anonymous

**Date:** 17 December 2026
**Tested by:** Nastassya-Git

## 1. Summary
A medical dataset with names removed was re-identified by linking it to a public list. 65% of the 1,200 patients were uniquely named, each with their medical condition. Applying k-anonymity reduced unique identification to 0% while keeping most of the data.

## 2. Scope
Two synthetic datasets built for this project, run on my own computer. No real person's data was used.

## 3. Finding
| | |
|---|---|
| **Name** | Re-identification of "anonymised" data by linkage |
| **Severity** | High: exposes names together with medical conditions |
| **Cause** | Quasi-identifiers (birth year, gender, postcode) were kept |

## 4. Method
1. Build a hospital release (quasi-identifiers + condition, no names) and a public voter list (names + the same quasi-identifiers).
2. For each patient, look up their birth year, gender and postcode in the voter list.
3. If exactly one person matches, record the name and the condition.
4. Apply k-anonymity at several values of k and repeat the attack.

## 5. Results

| Release | Rows kept | Uniquely named |
|---|---|---|
| Original | 1200/1200 | 779 (65%) |
| k=2 | 1194 (100%) | 0 |
| k=5 | 1163 (97%) | 0 |
| k=10 | 1096 (91%) | 0 |
| k=25 | 0 | - |

### What I noticed
- **Names were never needed.** The leak came entirely from three ordinary details that were left in.
- **A little protection goes a long way.** Even k=2 removed all unique identification.
- **Too much protection destroys the data.** At k=25, every row had to be dropped.

## 6. Impact
In a real release, anyone with a public list could attach names to private medical conditions. Under GDPR and the UAE PDPL, this is personal data, and such a release could breach both laws and harm the patients.

## 7. Fix
k-anonymity generalises the quasi-identifiers and suppresses rare rows, so every combination is shared by at least k people. This project used k=5 as a balance between privacy and keeping the data useful.

## 8. Limitations
- **k-anonymity is not the whole answer.** If everyone in a group shares the same condition, an attacker who narrows a patient to that group still learns the condition, without a unique match. This is called a homogeneity attack, and a stronger method called l-diversity addresses it.
- The data is synthetic, so a real dataset may behave differently, for example with rarer conditions or uneven group sizes.

## 9. Next step
I would add l-diversity, so that each group contains a mix of different conditions, not just a mix of people. That way an attacker who narrows a patient to one group still cannot be sure of their condition.
