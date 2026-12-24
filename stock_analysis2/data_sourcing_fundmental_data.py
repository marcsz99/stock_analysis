"""Download quarterly financial statements for a ticker universe using yfinance."""
from __future__ import annotations

import argparse
import pickle
import time
from pathlib import Path

import pandas as pd
import yfinance as yf

HERE = Path(__file__).resolve().parent
STATEMENT_TYPES = ("quarterly_income_stmt", "quarterly_balance_sheet", "quarterly_cashflow")


def load_tickers(path: Path) -> list[str]:
    frame = pd.read_csv(path, sep="\t")
    if "Symbol" not in frame.columns:
        raise ValueError("Ticker file must be tab-separated and contain a 'Symbol' column.")
    return frame["Symbol"].dropna().astype(str).str.strip().tolist()


def get_stock_data_fundemental(ticker_list, data_type, output, delay=1.0):
    if data_type not in STATEMENT_TYPES:
        raise ValueError(f"Unsupported statement type: {data_type}")
    data = {}
    for index, ticker in enumerate(ticker_list, start=1):
        data[ticker] = getattr(yf.Ticker(ticker), data_type)
        print(f"{index}/{len(ticker_list)}: downloaded {data_type} for {ticker}")
        if delay > 0 and index < len(ticker_list):
            time.sleep(delay)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("wb") as file:
        pickle.dump(data, file)
    print(f"Saved {len(data)} tickers to {output}")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tickers-file", type=Path, default=HERE / "s&p_500.txt")
    parser.add_argument("--output-dir", type=Path, default=HERE / "data/raw/fundamental")
    parser.add_argument("--delay", type=float, default=1.0)
    parser.add_argument("--statement-types", nargs="+", choices=STATEMENT_TYPES, default=list(STATEMENT_TYPES))
    args = parser.parse_args()
    tickers = load_tickers(args.tickers_file)
    for kind in args.statement_types:
        get_stock_data_fundemental(tickers, kind, args.output_dir / f"{kind}_us.pickle", args.delay)


if __name__ == "__main__":
    main()
