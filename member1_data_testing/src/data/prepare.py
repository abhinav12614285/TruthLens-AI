"""Download (optional), clean, de-duplicate, and split datasets 70/15/15."""

from __future__ import annotations

import csv
import hashlib
import random
from pathlib import Path

from member1_data_testing.src.data.clean import clean_text
from member1_data_testing.src.data.seed_corpus import build_seed_rows
from member1_data_testing.src.data.tables import write_csv
from member4_app_integration.src.paths import DATA_PROCESSED, DATA_RAW, ensure_dirs

AGREED_COLUMNS = ["text", "label", "source"]
DOWNLOAD_URL = (
    "https://raw.githubusercontent.com/lutzhamel/fake-news/master/data/fake_or_real_news.csv"
)


def _norm_label(value, invert: bool = False) -> int | None:
    if value is None:
        return None
    raw = str(value).strip().lower()
    if raw in {"", "nan", "none"}:
        return None
    fake_tokens = {
        "1",
        "fake",
        "false",
        "pants-fire",
        "pants on fire",
        "barely-true",
        "mostly-false",
        "misleading",
        "untrue",
    }
    real_tokens = {"0", "real", "true", "mostly-true", "correct"}
    if invert:
        if raw in {"0", "fake", "false"}:
            return 1
        if raw in {"1", "real", "true"}:
            return 0
    if raw in fake_tokens:
        return 1
    if raw in real_tokens:
        return 0
    if raw in {"half-true", "mixture", "mixture of true and false"}:
        return None
    try:
        number = int(float(raw))
    except ValueError:
        return None
    if invert:
        return 1 if number == 0 else 0 if number == 1 else None
    return 1 if number == 1 else 0 if number == 0 else None


def _lower_keys(row: dict) -> dict:
    return {str(k).strip().lower(): v for k, v in row.items()}


def _combine_text(row: dict) -> str:
    title = str(row.get("title") or "").strip()
    body = str(row.get("text") or row.get("statement") or row.get("news") or "").strip()
    if title and body:
        return f"{title}. {body}"
    return title or body


def _iter_rows(path: Path) -> list[dict]:
    sep = "\t" if path.suffix.lower() in {".tsv", ".txt"} else ","
    with path.open(encoding="utf-8", newline="", errors="replace") as handle:
        return [_lower_keys(row) for row in csv.DictReader(handle, delimiter=sep)]


def load_generic_csv(path: Path, source: str, invert: bool = False) -> list[dict]:
    out: list[dict] = []
    for row in _iter_rows(path):
        label_raw = row.get("label") or row.get("class") or row.get("target") or row.get("verdict") or row.get("type")
        label = _norm_label(label_raw, invert=invert)
        text = _combine_text(row)
        if label is None or not text:
            continue
        out.append({"text": text, "label": label, "source": source})
    if not out:
        raise ValueError(f"{path.name} has no usable text/label rows")
    return out


def load_isot(true_path: Path, fake_path: Path) -> list[dict]:
    rows: list[dict] = []
    for path, label in ((true_path, 0), (fake_path, 1)):
        for row in _iter_rows(path):
            text = _combine_text(row)
            if text:
                rows.append({"text": text, "label": label, "source": "isot"})
    return rows


def try_download_public_sample(dest: Path) -> Path | None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 1000:
        return dest
    try:
        import urllib.request

        urllib.request.urlretrieve(DOWNLOAD_URL, dest)
        if dest.exists() and dest.stat().st_size > 1000:
            return dest
    except Exception:
        return None
    return dest if dest.exists() else None


def collect_raw_frames() -> list[dict]:
    ensure_dirs()
    frames: list[dict] = []
    loaded_sources: set[str] = set()

    isot_true = DATA_RAW / "True.csv"
    isot_fake = DATA_RAW / "Fake.csv"
    if isot_true.exists() and isot_fake.exists():
        frames.extend(load_isot(isot_true, isot_fake))
        loaded_sources.add("isot")

    mapping = [
        ("WELFake.csv", "welfake", True),
        ("WELFake_Dataset.csv", "welfake", True),
        ("IFND.csv", "ifnd", False),
        ("IFND_dataset.csv", "ifnd", False),
        ("fake_or_real_news.csv", "fake_or_real_news", False),
        ("train.tsv", "liar", False),
        ("valid.tsv", "liar", False),
        ("test.tsv", "liar", False),
    ]
    known = {item[0] for item in mapping} | {"True.csv", "Fake.csv"}
    for name, source, invert in mapping:
        path = DATA_RAW / name
        if path.exists():
            try:
                frames.extend(load_generic_csv(path, source, invert=invert))
                loaded_sources.add(source)
            except Exception:
                continue

    for extra in DATA_RAW.glob("*.csv"):
        if extra.name in known:
            continue
        try:
            frames.extend(load_generic_csv(extra, extra.stem, invert=False))
        except Exception:
            continue

    downloaded = try_download_public_sample(DATA_RAW / "fake_or_real_news.csv")
    if downloaded and "fake_or_real_news" not in loaded_sources:
        try:
            frames.extend(load_generic_csv(downloaded, "fake_or_real_news", invert=False))
        except Exception:
            pass

    frames.extend(build_seed_rows())
    return frames


def fingerprint(text: str) -> str:
    compact = " ".join(str(text).lower().split())
    return hashlib.sha256(compact.encode("utf-8")).hexdigest()


def _stratified_split(rows: list[dict], test_size: float, seed: int) -> tuple[list[dict], list[dict]]:
    rng = random.Random(seed)
    by_label: dict[int, list[dict]] = {0: [], 1: []}
    for row in rows:
        by_label[int(row["label"])].append(row)
    left: list[dict] = []
    right: list[dict] = []
    for bucket in by_label.values():
        rng.shuffle(bucket)
        cut = max(1, int(round(len(bucket) * (1 - test_size)))) if len(bucket) > 2 else len(bucket)
        cut = min(cut, len(bucket) - 1) if len(bucket) > 1 else cut
        left.extend(bucket[:cut])
        right.extend(bucket[cut:])
    rng.shuffle(left)
    rng.shuffle(right)
    return left, right


def prepare_splits(random_state: int = 42) -> dict[str, list[dict]]:
    ensure_dirs()
    rows = collect_raw_frames()
    cleaned: list[dict] = []
    seen: set[str] = set()
    for row in rows:
        text = clean_text(str(row.get("text") or ""))
        if len(text) < 40:
            continue
        fp = fingerprint(text)
        if fp in seen:
            continue
        seen.add(fp)
        cleaned.append({"text": text, "label": int(row["label"]), "source": row.get("source", "unknown")})

    train, rest = _stratified_split(cleaned, 0.30, random_state)
    val, test = _stratified_split(rest, 0.50, random_state + 1)
    splits = {"train": train, "val": val, "test": test}
    for name, part in splits.items():
        write_csv(DATA_PROCESSED / f"{name}.csv", part, AGREED_COLUMNS)
    overlap = (
        {r["text"] for r in train} & {r["text"] for r in val}
        | {r["text"] for r in train} & {r["text"] for r in test}
        | {r["text"] for r in val} & {r["text"] for r in test}
    )
    if overlap:
        raise RuntimeError(f"Split leakage: {len(overlap)} overlapping texts")
    return splits


def split_summary(splits: dict[str, list[dict]]) -> list[dict]:
    rows = []
    for name, part in splits.items():
        rows.append(
            {
                "split": name,
                "rows": len(part),
                "fake": sum(1 for r in part if int(r["label"]) == 1),
                "real": sum(1 for r in part if int(r["label"]) == 0),
                "sources": ", ".join(sorted({str(r["source"]) for r in part})),
            }
        )
    return rows
