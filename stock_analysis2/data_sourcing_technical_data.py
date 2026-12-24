"""Download daily OHLCV history for a ticker universe using yfinance."""
from __future__ import annotations

import argparse
import pickle
import time
from pathlib import Path

import pandas as pd
import yfinance as yf

HERE = Path(__file__).resolve().parent


def load_tickers(path: Path) -> list[str]:
    frame = pd.read_csv(path, sep="\t")
    if "Symbol" not in frame.columns:
        raise ValueError("Ticker file must be tab-separated and contain a 'Symbol' column.")
    return frame["Symbol"].dropna().astype(str).str.strip().tolist()


def get_stock_data_technical(ticker_list, start, end, output, delay=1.0):
    data = {}
    for index, ticker in enumerate(ticker_list, start=1):
        data[ticker] = yf.Ticker(ticker).history(start=start, end=end, interval="1d")
        print(f"{index}/{len(ticker_list)}: downloaded {ticker}")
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
    parser.add_argument("--start", default="2021-09-30")
    parser.add_argument("--end", default="2023-09-30", help="yfinance end date is exclusive.")
    parser.add_argument("--output", type=Path, default=HERE / "data/raw/technical_us.pickle")
    parser.add_argument("--delay", type=float, default=1.0)
    args = parser.parse_args()
    get_stock_data_technical(load_tickers(args.tickers_file), args.start, args.end, args.output, args.delay)


if __name__ == "__main__":
    main()
