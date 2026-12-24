# Contributing

Thanks for considering a contribution.

## Before opening an issue
- Search existing issues to avoid duplicates.
- Include the operating system, Python version and relevant package versions.
- For bugs, provide a minimal reproducible example, expected behaviour and actual behaviour.
- Do not attach credentials, private financial information or large raw datasets.

## Pull requests
1. Open an issue first for substantial changes or new modelling approaches.
2. Keep pull requests focused and explain the motivation.
3. Update documentation when changing a workflow, input format or output.
4. Add tests for reusable functions where practical.
5. Check that notebooks run from a clean environment where feasible.
6. Do not commit generated pickle files, local ticker lists, notebook checkpoints, credentials or machine-specific absolute paths.

## Data and modelling standards
- Document data sources, retrieval dates, date ranges and transformations.
- Avoid look-ahead bias: use only information that would have been publicly available at the prediction date.
- Prefer chronological train/validation/test splits for time-series work.
- Compare models with transparent baseline approaches.
- Report limitations and avoid presenting experimental outputs as investment recommendations.

## Development setup
Create a virtual environment and install the dependencies listed in requirements.txt. The dependency list is a starting point and may need platform-specific adjustments.

## Licence
By submitting a contribution, you agree that it may be distributed under the repository's MIT Licence.
