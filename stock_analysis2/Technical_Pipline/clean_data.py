"""Clean a technical-data pickle by removing empty or incomplete ticker histories."""
from __future__ import annotations

import argparse
import pickle
from pathlib import Path

import pandas as pd


def tech_clean(dataset):
    clean_dataset, removed_tickers = {}, []
    for ticker, frame in dataset.items():
        if frame is None or frame.empty:
            removed_tickers.append(ticker)
            continue
        first = pd.Timestamp(frame.index[0]).strftime("%d-%m-%Y")
        last = pd.Timestamp(frame.index[-1]).strftime("%d-%m-%Y")
        if first != "30-09-2021" or last != "29-09-2023":
            removed_tickers.append(ticker)
        else:
            clean_dataset[ticker] = frame
    return clean_dataset, removed_tickers


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Trusted pickle containing {ticker: DataFrame}.")
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parent / "clean_technical_data.pickle")
    args = parser.parse_args()
    # Pickle can execute arbitrary code during loading: use trusted input files only.
    with args.input.open("rb") as file:
        dataset = pickle.load(file)
    cleaned, removed = tech_clean(dataset)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("wb") as file:
        pickle.dump(cleaned, file)
    print(f"Kept {len(cleaned)} tickers; removed {len(removed)}. Saved to {args.output}")


if __name__ == "__main__":
    main()
