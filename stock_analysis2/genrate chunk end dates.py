"""Generate ARIMA chunk-end dates from a prepared fundamental-data pickle."""
from __future__ import annotations

import argparse
import pickle
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Trusted fundamental-data pickle.")
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parent / "chunk_end_dates.pickle")
    args = parser.parse_args()
    # Pickle can execute arbitrary code during loading: use trusted input files only.
    with args.input.open("rb") as file:
        fundamental_data = pickle.load(file)
    if "AOS" not in fundamental_data:
        raise KeyError("Ticker 'AOS' is missing from the fundamental dataset.")
    dates = list(fundamental_data["AOS"].columns)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("wb") as file:
        pickle.dump(dates, file)
    print(f"Saved {len(dates)} chunk dates to {args.output}")


if __name__ == "__main__":
    main()
