# Berlin Air Quality Data Science

A Python and CSV-based project for organizing and transforming Berlin air-quality measurements.

## Overview

The repository collects hourly and daily Berlin measurement data for several pollutants and includes a processing script that combines separate station CSV files into a consolidated master dataset.

Covered pollutants include:

- Particulate matter PM10
- Particulate matter PM2.5
- Ozone
- Nitrogen oxides
- Nitrogen dioxide
- Nitrogen monoxide

## Features

- Raw hourly and daily pollutant CSV data
- Multiple Berlin measurement stations
- Monthly and annual data organization
- Data reshaping from wide to long format
- Merging of pollutant datasets
- Optional station metadata enrichment
- Export as a semicolon-separated UTF-8 CSV

## Technology Stack

- Python
- pandas
- CSV data processing
- Glob-based file discovery

## Repository Structure

```text
.
├── TagswertStoff.py                     # Daily-value transformation script
├── master_TAGESWERTE_2020-2025.csv      # Consolidated daily dataset
├── Berlin Data/
│   ├── StundenWert/                     # Hourly measurements
│   │   ├── Feinstaub (PM10)/
│   │   ├── Feinstaub (PM2,5)/
│   │   ├── Ozon/
│   │   ├── Stickoxide/
│   │   ├── Stickstoffdioxid/
│   │   └── Stickstoffmonoxid/
│   └── Tagswert/                        # Daily measurements and station data
└── .vscode/settings.json
```

## Setup

Create a virtual environment and install pandas:

```bash
git clone https://github.com/othman-aldaood/Air_quality_Berlin_Data_Science.git
cd Air_quality_Berlin_Data_Science
python3 -m venv .venv
source .venv/bin/activate
python -m pip install pandas
```

## Run the Processing Script

The script currently expects the project and data paths shown inside `TagswertStoff.py`.

```bash
python TagswertStoff.py
```

Before running, verify:

- `base_path` points to the repository's `Berlin Data/Tagswert/Stoffe` data directory.
- `stations_metadaten.csv` exists if station names or types should be merged.
- Pollutant folder names match the names in the script.

The script generates `master_TAGESWERTE_2020-2025.csv`.

## Data Notes

- CSV sources use German column and encoding conventions.
- The script handles Latin-1 input and UTF-8-SIG output.
- Decimal separators and semicolon delimiters are normalized during processing.
- The consolidated output includes date, year, month, weekday, station code, and pollutant values.

## License

No license has been specified for this repository.
