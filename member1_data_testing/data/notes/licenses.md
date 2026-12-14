# Dataset licences and notes (Member 1)

Record where each file came from before training. Do not redistribute a dataset if its licence forbids it.

| Dataset | Typical use | Licence / source to verify |
| --- | --- | --- |
| fake_or_real_news (Hamel) | Article-level FAKE/REAL | GitHub educational dump — check repo licence |
| WELFake | Combined article corpus | Kaggle / paper — follow Kaggle terms |
| ISOT Fake News | True.csv / Fake.csv | University of Victoria research use |
| LIAR | Short political claims | University of California, Santa Barbara research |
| IFND | Indian fake/real news | Dataset authors / paper terms |

**Label convention for this project:** `1 = fake`, `0 = real`.
WELFake commonly uses the opposite integers and must be inverted.

Publisher names (Reuters, AP, PTI, ANI, …) are stripped so the style model cannot cheat by memorising the agency.
