"""Build data/*.csv and data/*.parquet from the three source CSVs in data/raw/.

Minimal on purpose: snake_case names, correct dtypes, empty strings as null. Nothing is
filtered, imputed, de-duplicated or derived. The curated host columns are joined to `editions`.
Missing raw files are downloaded from the pinned commit; every raw file is checked by SHA-256.
"""

import hashlib
import urllib.request
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA, RAW, REF = ROOT / "data", ROOT / "data" / "raw", ROOT / "data" / "reference"
COMMIT = "aa4e1b61718cb8c2e698d2b81ce75737e8c6d87a"
URL = f"https://raw.githubusercontent.com/moderndive/olympicAthletes/{COMMIT}/data-raw/"
SOURCES = {
    "olympics": (
        "athlete_events_through_2026.csv",
        "b010d575cf3d3f2e2eb8b73b1a4fb833c0766a56fe66ab7b213dab73af6fdded",
        315_094,
    ),
    "medal_table": (
        "medal_table_summary.csv",
        "a3deb5cbe400acfd06dbf0b9e36689c79765cafe6db1deacda313d72e307c5ac",
        1_929,
    ),
    "editions": (
        "edition_metadata.csv",
        "e88aee31e035916872ec70821fd3a7ece35202260d820613c7040a22e5cb2731",
        62,
    ),
}
INTS = {"id", "year", "age", "edition_id", "gold", "silver", "bronze", "total"}
INTS |= {"participants", "nocs", "medal_events", "disciplines"}
FLOATS = {"height", "weight", "lat", "lon"}
DATES = {"opening_ceremony", "closing_ceremony"}


def fetch(filename: str, sha256: str) -> Path:
    path = RAW / filename
    if not path.exists():
        RAW.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(URL + filename, path)
    found = hashlib.sha256(path.read_bytes()).hexdigest()
    if found != sha256:
        raise SystemExit(f"{filename}: SHA-256 {found} is not the pinned {sha256}")
    return path


def read(path: Path) -> pd.DataFrame:
    # Only an empty field is missing: "NA"-like strings would be real values.
    df = pd.read_csv(path, dtype="string", keep_default_na=False, na_values=[""], encoding="utf-8")
    df.columns = [c.lower() for c in df.columns]
    return set_dtypes(df)


def set_dtypes(df: pd.DataFrame) -> pd.DataFrame:
    for col in df.columns:
        if col in INTS:
            whole = pd.to_numeric(df[col])
            df[col] = whole.astype("int64") if whole.notna().all() else whole.astype("Int64")
        elif col in FLOATS:
            df[col] = pd.to_numeric(df[col]).astype("float64")
        elif col in DATES:
            df[col] = pd.to_datetime(df[col], format="%Y-%m-%d")
    return df


def main() -> None:
    for name, (filename, sha256, rows) in SOURCES.items():
        df = read(fetch(filename, sha256))
        if name == "editions":
            hosts = read(REF / "hosts.csv")
            df = df.merge(hosts, on="edition_id", how="left", validate="one_to_one")
        assert len(df) == rows, f"{name}: {len(df)} rows, expected {rows}"
        df.to_csv(DATA / f"{name}.csv", index=False, lineterminator="\n", encoding="utf-8")
        df.to_parquet(DATA / f"{name}.parquet", index=False)
        pd.testing.assert_frame_equal(
            read(DATA / f"{name}.csv"), pd.read_parquet(DATA / f"{name}.parquet")
        )
        print(f"{name}: {len(df):,} rows x {df.shape[1]} columns, CSV and Parquet identical")


if __name__ == "__main__":
    main()
