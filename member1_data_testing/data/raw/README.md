# Raw datasets (Member 1)

Place downloaded CSVs here. The prep script maps them into the agreed columns:
`text`, `label` (1 = fake, 0 = real), `source`.

| Dataset | Typical files | Notes |
| --- | --- | --- |
| fake_or_real_news | auto-downloaded if missing | `title`, `text`, `label` as FAKE/REAL |
| WELFake | `WELFake.csv` | Often `0 = fake`, `1 = real` — inverted to our format |
| ISOT | `True.csv`, `Fake.csv` | Datelines like `(Reuters)` are stripped |
| LIAR | `train.tsv`, `valid.tsv`, `test.tsv` | Short claims; half-true rows are dropped |
| IFND | `IFND.csv` or similar | Indian English news; label column auto-detected |

Do not commit large raw files. Processed splits go in `member1_data_testing/data/processed/`.
