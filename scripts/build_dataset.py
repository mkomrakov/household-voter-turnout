"""Build the two-voter household sample from the Yale replication data."""

import argparse
import hashlib
import json
import shutil
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RAW_FILE = DATA / "raw" / "social_pressure.tab"
SOURCE_URL = "https://dataverse.yale.edu/api/access/datafile/42238"
SOURCE_COLUMNS = ["hh_id", "hh_size", "cluster", "treatment", "p2004", "voted"]
TREATMENT_LABELS = {0: "Control", 1: "Hawthorne", 2: "Civic Duty", 3: "Neighbors", 4: "Self"}
# Published individual-level rates, rounded to one decimal percentage point.
REFERENCE_RATES = {
    "Control": 29.7, "Hawthorne": 32.2, "Civic Duty": 31.5, "Neighbors": 37.8, "Self": 34.5,
}


def get_source(source: Path | None) -> Path:
    if source is not None:
        return source
    if RAW_FILE.is_file():
        return RAW_FILE

    RAW_FILE.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=RAW_FILE.parent, suffix=".tab", delete=False) as temporary:
        downloaded = Path(temporary.name)
    try:
        with downloaded.open("wb") as file, urlopen(SOURCE_URL, timeout=90) as response:
            shutil.copyfileobj(response, file)
        read_source(downloaded)
        downloaded.replace(RAW_FILE)
    finally:
        downloaded.unlink(missing_ok=True)
    return RAW_FILE


def read_source(path: Path) -> pd.DataFrame:
    if path.suffix.lower() == ".dta":
        voters = pd.read_stata(path, columns=SOURCE_COLUMNS, convert_categoricals=False)
    else:
        voters = pd.read_csv(path, sep="\t", usecols=SOURCE_COLUMNS)
    if len(voters) != 344_084 or voters.isna().any().any():
        raise ValueError("Expected 344,084 voters and complete values in the source fields.")
    if not voters["voted"].isin([0, 1]).all() or not voters["p2004"].isin([0, 1]).all():
        raise ValueError("Turnout fields must use 0 and 1.")
    voters["arm"] = voters["treatment"].map(TREATMENT_LABELS)
    if voters["arm"].isna().any():
        raise ValueError("Found an unknown treatment code.")
    return voters


def build(source: Path) -> None:
    voters = read_source(source)
    benchmarks = voters.groupby("arm", sort=True)["voted"].agg(voters="size", turnout="mean")
    if (benchmarks["turnout"].mul(100).round(1).to_dict() != REFERENCE_RATES):
        raise ValueError("Individual turnout rates differ from the published results.")

    households = voters.groupby("hh_id", sort=True)
    if households.ngroups != 180_002:
        raise ValueError("Expected 180,002 household IDs.")
    if households[["hh_size", "cluster", "arm"]].nunique().gt(1).any().any():
        raise ValueError("Household members must share a size, block, and treatment.")

    pairs = voters.loc[voters["hh_size"].eq(2)]
    if not pairs.groupby("hh_id").size().eq(2).all():
        raise ValueError("Each household with a reported size of two must have two voter records.")
    eligible = pairs.loc[pairs["arm"].isin(["Neighbors", "Self"])]
    sample = eligible.groupby("hh_id", sort=True).agg(
        block_id=("cluster", "first"),
        arm=("arm", "first"),
        votes_2006=("voted", "sum"),
        votes_2004=("p2004", "sum"),
    ).reset_index(names="household_id")
    for column in ["household_id", "block_id", "votes_2006", "votes_2004"]:
        sample[column] = sample[column].astype(int)
    sample["both_voted_2006"] = sample["votes_2006"].eq(2).astype(int)
    sample["both_arms_in_block"] = sample.groupby("block_id")["arm"].transform("nunique").eq(2).astype(int)

    overlap = sample.loc[sample["both_arms_in_block"].eq(1)]
    with source.open("rb") as file:
        digest = hashlib.file_digest(file, "sha256").hexdigest()
    flow = {
        "source_sha256": digest,
        "source_voters": len(voters),
        "source_households": households.ngroups,
        "two_voter_households_all_arms": int(pairs["hh_id"].nunique()),
        "eligible_households": len(sample),
        "eligible_blocks": int(sample["block_id"].nunique()),
        "main_households": len(overlap),
        "main_blocks": int(overlap["block_id"].nunique()),
    }
    DATA.mkdir(exist_ok=True)
    sample.to_csv(DATA / "households.csv", index=False)
    benchmarks.to_csv(DATA / "source_turnout.csv", float_format="%.8f")
    (DATA / "sample_flow.json").write_text(json.dumps(flow, indent=2) + "\n")
    print(f"Built {len(sample):,} eligible households. The main model uses {len(overlap):,}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, help="Use a local copy of the Yale .tab or .dta file.")
    build(get_source(parser.parse_args().source))
