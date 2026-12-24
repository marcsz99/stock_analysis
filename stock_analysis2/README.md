# Stock Analysis 2

A collection of Python scripts and Jupyter notebooks for collecting, cleaning and exploring US stock-market data, engineering technical and fundamental features, and experimenting with time-series forecasting and machine-learning models.

The project is organised as a set of research workflows rather than one end-to-end application. Data is passed between stages using pandas DataFrames and Python pickle files.

> **Status:** Research / experimental code. The notebooks document experiments and modelling ideas; they should not be treated as a production trading system or as evidence of a profitable strategy.

## Contents

- [Project overview](#project-overview)
- [Workflow at a glance](#workflow-at-a-glance)
- [Repository layout](#repository-layout)
- [Data sources and formats](#data-sources-and-formats)
- [Fundamental-data workflow](#fundamental-data-workflow)
- [Technical-data workflow](#technical-data-workflow)
- [Models and experiments](#models-and-experiments)
- [Environment and setup](#environment-and-setup)
- [Running the workflows](#running-the-workflows)
- [Important implementation notes](#important-implementation-notes)
- [Limitations and future improvements](#limitations-and-future-improvements)

## Project overview

The project explores whether historical market data and company financial information can be transformed into useful inputs for stock analysis and prediction.

It contains several related but distinct workstreams:

1. **Data collection** – downloads daily market data, quarterly financial statements and earnings-date information using `yfinance`.
2. **Fundamental-data preparation** – examines financial statement coverage, selects commonly available attributes, filters companies and experiments with imputing missing values.
3. **Technical-data preparation** – cleans historical price data and builds rolling historical windows.
4. **Feature engineering** – calculates historical returns and return variance, and creates sequence datasets for neural-network experiments.
5. **Forecasting experiments** – tests ARIMA forecasts on smoothed closing prices and trains an LSTM regression model on sequences of OHLCV data.

The workflows use the S&P 500 as their stock universe, sourced from a local tab-separated file in the data-collection scripts.

## Workflow at a glance

```text
S&P 500 ticker list
        |
        v
 yfinance data collection
        |
        +----------------------+-----------------------+
        |                      |                       |
        v                      v                       v
 Daily price data       Quarterly statements      Earnings dates
        |                      |
        v                      v
 Technical cleaning     Fundamental exploration
        |                      |
        +----------+-----------+
                   |
          Feature / dataset preparation
                   |
          +--------+---------+
          |                  |
          v                  v
      ARIMA study        LSTM study
   smoothed close       OHLCV sequences
          |                  |
          v                  v
  3-month forecasts   3-month price-ratio
                      regression target

Additional feature-engineering experiments calculate historical returns
over 1, 3, 6 and 12 months, plus variance of monthly returns.
```

This is a conceptual map of the repository. The scripts and notebooks are not wired together by a single orchestrator, and some steps require manually generated intermediate files.

## Repository layout

The main files in `stock_analysis2/` include:

| File / folder | Purpose |
|---|---|
| `data_sourcing_technical_data.py` | Downloads daily historical price data for the ticker universe and saves it as a pickle. |
| `data_sourcing_fundmental_data.py` | Downloads quarterly income statements, balance sheets and cash-flow statements. |
| `data_sourcing_earnings_data.py` | Downloads earnings-date information for each ticker. |
| `Fundamental_data_explore.ipynb` | Explores statement coverage, selects modelling attributes and filters stocks. |
| `Fundamental_array_non_impute.ipynb` | Converts the prepared fundamental data into quarter-indexed arrays/DataFrames. |
| `Fundamental_impute_df.ipynb` | Uses `miceforest` to estimate missing fundamental values. |
| `LSTM_dataset_genration.ipynb` | Builds six-month OHLCV sequences and future-price-ratio targets for the LSTM. |
| `LSTM_optimisation.ipynb` | Flattens the sequence dataset, trains a PyTorch LSTM and experiments with hyperparameters. |
| `gradient_pred.ipynb` | Calculates historical returns over several horizons and variance of monthly returns. Despite its name, the inspected notebook primarily performs feature engineering rather than fitting a gradient-boosting model. |
| `ARMIA_smoothing_selection.ipynb` | Earlier ARIMA experiment comparing smoothing periods using historical data and forecast errors. |
| `Technical_Pipline/` | Reusable technical-data cleaning and ARIMA forecasting scripts. The folder name is spelled this way in the repository. |

There may also be saved `.pickle` files containing raw, cleaned or model-ready intermediate datasets. These are generated artefacts, not source code.

## Data sources and formats

### External data

The collection scripts use:

- **Yahoo Finance via `yfinance`** for daily OHLCV history, quarterly financial statements and earnings dates.
- **A local S&P 500 ticker file** (`s&p_500.txt`) to define the universe of companies.

The technical-data collection script requests daily history from **30 September 2021 to 30 September 2023**. The end date passed to `yfinance` is exclusive, so the actual last available trading date may be earlier.

### Data structures

The downloaded data is generally stored as dictionaries keyed by ticker:

- Technical data: `{ticker: pandas.DataFrame}`, indexed by trading date.
- Fundamental data: `{ticker: pandas.DataFrame}`, with financial statement attributes as rows and reporting periods as columns.
- Earnings data: `{ticker: pandas.DataFrame or provider result}`.

Intermediate datasets are serialised with Python's `pickle` module. Pickle files are Python-specific and should only be loaded from trusted sources.

## Fundamental-data workflow

The fundamental-data notebooks prepare quarterly financial information for potential modelling.

### 1. Download statements

`data_sourcing_fundmental_data.py` uses a shared function, `get_stock_data_fundemental(ticker_lst, data_type)`, to retrieve a selected yfinance property for each ticker. It is called for:

- `quarterly_income_stmt`
- `quarterly_balance_sheet`
- `quarterly_cashflow`

The results are saved as separate pickle files.

### 2. Explore attribute coverage

`Fundamental_data_explore.ipynb`:

1. Loads the three statement datasets.
2. Removes tickers whose statement data is empty in any of the three categories.
3. Counts how many companies contain each financial-statement attribute.
4. Initially retains attributes present for at least 80% of the remaining companies.
5. Combines balance-sheet, income-statement and cash-flow attributes for each ticker.
6. Checks quarterly completeness and retains attributes with complete quarterly data for at least 450 companies.
7. Counts each company's complete selected attributes and retains companies with at least 50.

The resulting dictionary is saved as `final_fundamental_dict.pickle`; the selected attribute set is saved as `fundamental_modeling_attributes.pickle`.

These thresholds are hard-coded research choices, not universal definitions of useful financial variables.

### 3. Create quarter-oriented datasets

`Fundamental_array_non_impute.ipynb` converts the per-company fundamental DataFrames into a list of DataFrames, one per quarter. Each resulting DataFrame has companies as rows and financial attributes as columns.

The output is saved as `array_non_impute.pickle`.

### 4. Experiment with missing-value imputation

`Fundamental_impute_df.ipynb` uses `miceforest` and its `ImputationKernel` to create multiple completed versions of each quarter's data. The notebook uses five imputed datasets and averages their completed values to produce one DataFrame per quarter.

The result is saved as `imputed_dataset_fundamental.pickle`.

**Important:** Imputation estimates missing values; it does not recover known facts. Imputed values should be validated and their uncertainty considered before they are used in a model.

## Technical-data workflow

### 1. Download daily prices

`data_sourcing_technical_data.py` loops through the ticker list, requests daily history using `yfinance`, and writes the ticker-to-DataFrame dictionary to `technical_us.pickle`.

The script sleeps for five seconds between ticker requests. This makes collection slow, but reduces request frequency.

### 2. Clean the technical dataset

`Technical_Pipline/clean_data.py` accepts a pickle filepath as its first command-line argument. It removes:

- Tickers with empty price histories.
- Tickers whose first or last recorded dates do not match the expected boundaries (30 September 2021 and 29 September 2023).

It writes `clean_technical_data.pickle` in the current working directory.

Example:

```bash
python Technical_Pipline/clean_data.py path/to/technical_us.pickle
```

The date-boundary check is deliberately strict: a ticker with otherwise useful data can be excluded if its first or last trading record differs from the expected date.

### 3. Generate ARIMA forecasts

`Technical_Pipline/armia.py` loads:

- `clean_technical_data.pickle`
- `chunk_end_dates.pickle`

For each ticker and each supplied chunk-end date, it:

1. Extracts the preceding 12 months of closing prices.
2. Smooths the prices by averaging groups of trading observations. The smoothing period is adjusted for the number of observations in the chunk.
3. Fits a non-seasonal ARIMA model using `pmdarima.auto_arima`, with first differencing (`d=1`).
4. Forecasts approximately 90 days ahead, expressed as a number of smoothed periods.
5. Stores the forecast relative to the final smoothed observation, together with a transformation of the forecast confidence bounds.

The script runs smoothing periods of 20, 30 and 40 days. It combines these predictions into date-indexed DataFrames and saves them as `ARMIA_dfs.pickle`.

The spelling `ARMIA` is retained in filenames and class names for compatibility with the repository; the statistical method is **ARIMA**.

## Models and experiments

### ARIMA: forecasts from smoothed closing prices

The ARIMA experiments investigate whether smoothing daily closing prices improves three-month-ahead forecasts.

The earlier `ARMIA_smoothing_selection.ipynb` compares smoothing windows using Mean Squared Error (MSE) and Symmetric Mean Absolute Percentage Error (SMAPE). It also examines forecast confidence intervals.

The later `Technical_Pipline/armia.py` applies the approach to rolling 12-month chunks and multiple stocks.

### LSTM: sequence-to-one regression

The LSTM workflow uses five daily market features:

- Open
- High
- Low
- Close
- Volume

`LSTM_dataset_genration.ipynb` divides each stock's historical data into six-month sequences. It standardises each sequence using `sklearn.preprocessing.StandardScaler` and saves the resulting dataset as `standardised_LSTM_data.pickle`.

The intended target is the ratio:

```text
closing price approximately three months after the sequence end
----------------------------------------------------------------
                 closing price at the sequence end
```

For example, a target of 1.05 represents a 5% increase over the period; a target of 0.95 represents a 5% decrease.

`LSTM_optimisation.ipynb` then:

1. Flattens the stock-grouped sequences into input samples and targets.
2. Creates a random 80/20 train/test split.
3. Converts samples into batches and PyTorch tensors.
4. Defines an LSTM followed by fully connected layers, ReLU activations and dropout.
5. Trains with Adam and mean squared error loss.
6. Evaluates using MSE and SMAPE.
7. Experiments with learning rate, hidden size and an early-stopping-style loss-change threshold.

The notebook also checks Apple's Metal Performance Shaders (MPS) backend to compare CPU and Mac GPU execution.

The hyperparameter values explored in the notebook are experimental results, not a guarantee of generalisation to unseen periods or future market conditions.

### Historical return and variance features

`gradient_pred.ipynb` calculates features for each stock and reporting date:

- 1-month return
- 3-month return
- 6-month return
- 12-month return
- Variance of monthly returns over the preceding 12 months

The return is calculated as:

```text
(last closing price - first closing price) / first closing price
```

These features are useful descriptive inputs for further analysis. The inspected notebook does not itself demonstrate a completed gradient-boosting training and evaluation pipeline.

## Environment and setup

The repository does not currently provide a pinned, reproducible environment specification. The imports in the scripts and notebooks indicate that the workflows use the following packages:

- Python 3
- pandas
- NumPy
- yfinance
- matplotlib
- scikit-learn
- pmdarima
- miceforest
- PyTorch
- Jupyter Notebook / JupyterLab

A starting environment can be created with:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install pandas numpy yfinance matplotlib scikit-learn pmdarima miceforest torch jupyter
```

On Windows, activate the environment with:

```powershell
.venv\Scripts\Activate.ps1
```

Package compatibility can depend on the Python version and operating system, particularly for PyTorch, `miceforest` and `pmdarima`. The command above is a starting point, not a verified lockfile.

## Running the workflows

The project currently relies on intermediate files and local paths. A typical manual workflow is:

1. Prepare an S&P 500 ticker file named `s&p_500.txt` in the location expected by the collection scripts. It must be tab-separated and contain a `Symbol` column.
2. Update the input and output paths in the data-sourcing scripts for your machine.
3. Run the technical, fundamental and earnings data collection scripts as needed.
4. Run `Fundamental_data_explore.ipynb` to create the cleaned fundamental dataset and modelling-attribute list.
5. Run `Fundamental_array_non_impute.ipynb` and, if required, `Fundamental_impute_df.ipynb` to create quarter-oriented datasets.
6. For the technical workflow, run `Technical_Pipline/clean_data.py` with the technical-data pickle as its argument.
7. Prepare `chunk_end_dates.pickle` in the format expected by the ARIMA script, then run `Technical_Pipline/armia.py` from a working directory where its input pickle files can be found.
8. Run the LSTM dataset-generation notebook before the LSTM optimisation notebook.
9. Run the feature-engineering notebook separately if historical return and variance features are required.

Notebook execution order matters because some notebooks rely on files created by earlier notebooks. The notebooks also contain machine-specific working-directory changes that must be adapted.

## Important implementation notes

The following details are important when interpreting or attempting to reproduce the experiments:

- **Local paths:** Several scripts and notebooks refer to absolute paths under the original author's Windows or macOS user directories. These need to be replaced with paths valid on your machine.
- **Ticker universe:** The S&P 500 list is an external input and is not generated by the scripts.
- **Provider data can change:** Yahoo Finance data availability, ticker coverage, corporate-action adjustments and historical statement values may change over time.
- **Date alignment:** Trading calendars, time zones, missing trading days and quarterly reporting dates need careful handling when joining technical and fundamental data.
- **Strict cleaning:** The technical cleaner drops stocks unless their first and last dates exactly match the expected dates.
- **LSTM target construction:** The dataset notebook should be checked carefully before a clean rerun. In the target-building function, the code refers to `end_date` rather than the loop's `end_dates[chunk]` value, and it looks up the date three months later by exact index match. This can cause incorrect targets or lookup failures.
- **LSTM evaluation split:** The notebook uses a random sample-level train/test split. Because samples come from multiple dates and stocks, this is not equivalent to a chronological out-of-time test. Overlapping or related observations may appear on both sides of the split.
- **LSTM batching:** The split size is rounded to a multiple of eight, while the batching function defaults to batches of 16 and reshapes each batch to that size. The final batch can therefore fail when its size is not 16.
- **ARIMA confidence output:** The pipeline stores the ratio of the upper and lower confidence bounds (`upper / lower`), not the interval width (`upper - lower`). This should be checked before interpreting that value as uncertainty.
- **Forecast evaluation:** A valid backtest should ensure that every feature was available at the forecast date and that test periods are strictly later than training periods.
- **Pickle files:** Only load pickle files you trust; unpickling can execute arbitrary code.

## Limitations and future improvements

Potential next steps to make the project easier to reproduce and extend:

1. Replace absolute paths with a central configuration file or command-line arguments.
2. Add a `requirements.txt` or `pyproject.toml` with tested package versions.
3. Add a documented data directory structure and avoid committing large generated datasets where possible.
4. Separate reusable data-processing and modelling code from exploratory notebooks.
5. Add validation for missing tickers, duplicate rows, missing dates and unexpected data shapes.
6. Correct and test the LSTM target-date and batching logic.
7. Use chronological, point-in-time backtesting and ensure fundamental features are only used after their public release dates.
8. Record model parameters, data windows, random seeds and evaluation results for each experiment.
9. Compare predictions against simple baselines (for example, no price change or historical mean return).
10. Add tests for the cleaning, feature-generation and forecasting functions.

## Disclaimer

This repository is an educational and experimental stock-analysis project. Forecasts and model outputs are not investment recommendations. Historical performance does not guarantee future results, and the code has not been established as a reliable basis for live trading.
