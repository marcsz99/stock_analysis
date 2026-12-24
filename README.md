# Stock Analysis

Research project exploring US equity data, company fundamentals, feature engineering and forecasting with statistical and machine-learning methods.

This repository contains research scripts and Jupyter notebooks, not a single production-ready application. Workflows are partly manual and use intermediate files. Forecasts are experimental and are **not investment advice**.

## Research areas

- **Data collection:** daily OHLCV prices, quarterly financial statements and earnings-date information via yfinance.
- **Fundamental data:** statement coverage analysis, feature selection and missing-value imputation with MICE.
- **Technical data:** historical price cleaning and rolling-window preparation.
- **Feature engineering:** multi-horizon returns and return variance.
- **Forecasting experiments:** ARIMA models on smoothed closing prices and an LSTM model using OHLCV sequences.

See [stock_analysis2/README.md](stock_analysis2/README.md) for the detailed walkthrough of the original research workflows.

## Repository layout

~~~text
stock_analysis/
├── README.md
├── LICENSE
├── .gitignore
├── requirements.txt
└── stock_analysis2/
    ├── data_sourcing_*.py
    ├── Technical_Pipline/
    ├── *.ipynb
    └── README.md
~~~

## Getting started

### 1. Clone and create an environment

~~~bash
git clone https://github.com/marcsz99/stock_analysis.git
cd stock_analysis
python -m venv .venv
~~~

Activate it:

~~~bash
# macOS / Linux
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1
~~~

### 2. Install dependencies

~~~bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
~~~

Some dependencies (notably PyTorch, miceforest and pmdarima) have platform- and Python-version-specific installation requirements. The dependency file is an initial list; a fully tested lockfile has not yet been established.

### 3. Prepare a ticker universe

The data-collection scripts expect a tab-separated ticker file with a Symbol column. Supply its path when running a script. The historical S&P 500 ticker list used in the original experiments is not bundled with this repository.

### 4. Download data

~~~bash
python stock_analysis2/data_sourcing_technical_data.py \
  --tickers-file /path/to/tickers.txt \
  --output stock_analysis2/data/raw/technical_us.pickle

python stock_analysis2/data_sourcing_fundmental_data.py \
  --tickers-file /path/to/tickers.txt \
  --output-dir stock_analysis2/data/raw/fundamental

python stock_analysis2/data_sourcing_earnings_data.py \
  --tickers-file /path/to/tickers.txt \
  --output stock_analysis2/data/raw/earnings_us.pickle
~~~

Collection makes external requests to Yahoo Finance and can take time. Respect the data provider's terms and availability.

### 5. Explore the notebooks

Run Jupyter from the repository root:

~~~bash
jupyter lab
~~~

The notebooks are research workflows and may require intermediate datasets produced by earlier notebooks. See the detailed project guide for execution order and known caveats.

## Data and reproducibility

- Generated data, local ticker lists, model artefacts and Python pickle files are excluded from Git by default. Run the collection and processing workflows to regenerate local data.
- Never load pickle files from untrusted sources: Python unpickling can execute arbitrary code.
- Provider data can change. Record the ticker universe, retrieval date, date range, package versions and model settings when reproducing an experiment.
- Financial statements must be aligned by public release/availability dates, not merely fiscal quarter end, to avoid look-ahead bias.

## Contributing

Issues and pull requests are welcome. Please include a clear description, steps to reproduce bugs, and tests or notebook outputs where practical. Keep generated datasets, credentials and personal machine paths out of commits.

## Disclaimer

This repository is for educational and research purposes only. It does not provide financial advice, investment recommendations or guarantees of future performance. Historical backtests and model outputs may be affected by data leakage, survivorship bias, provider revisions and other limitations. Do not use this code as the sole basis for investment or trading decisions.

## Licence

This project is licensed under the **MIT Licence**. You may use, copy, modify, merge, publish, distribute, sublicense and/or sell copies of the software, subject to the conditions in the [MIT Licence](LICENSE). The licence requires preservation of the copyright and permission notice. See the [full licence text](LICENSE).
