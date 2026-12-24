# Data and reproducibility

This project uses external Yahoo Finance data and local intermediate files.

## Ticker input
The data-sourcing scripts accept a tab-separated text file with a Symbol column. The ticker universe is intentionally not included: membership changes over time and the original local file is not part of the repository.

## Generated files
Raw downloads, cleaned datasets, imputation outputs and model artefacts should be stored locally under data/ (or another configured output directory), not committed to Git. These files can be large, provider-dependent and difficult to reproduce exactly.
Python pickle files should only be loaded from trusted sources. Loading an untrusted pickle can execute arbitrary code.

## Record enough context
- Ticker universe and its source/date.
- Data provider and retrieval date.
- Start and end dates (including whether the end date is exclusive).
- Python and package versions.
- Data cleaning and feature-engineering choices.
- Model configuration, random seeds and train/test date ranges.

## Avoid look-ahead bias
Financial statement values should be joined to market data using the date on which the information became publicly available, not simply the fiscal period end. Evaluation should use chronological splits and should account for survivorship bias, corporate actions and changes to provider data.
