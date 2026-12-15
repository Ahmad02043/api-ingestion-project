# API Ingestion Pipeline

A modular Python-based API ingestion project that extracts data from a REST API, validates and transforms records, and stores processed data in JSON, CSV, and SQLite formats.

The project demonstrates practical data engineering concepts, including API extraction, pagination, data validation, transformation, storage, error handling, logging, automated testing, and configuration management.

## Features

- REST API data extraction
- Page-based API pagination
- Raw JSON data storage
- Data validation using Pydantic
- Data transformation using Pandas
- Missing-value handling and duplicate removal
- Processed data storage in CSV format
- SQLite database integration
- SQLite UPSERT operations
- Database schema migration
- Retry mechanism with exponential backoff
- Handling of API errors and request timeouts
- Structured application logging
- Automated testing using Pytest
- Test coverage reporting
- Centralized configuration management
- Environment variable support using python-dotenv

## Technology Stack

- Python
- Requests
- Pydantic
- Pandas
- SQLite
- python-dotenv
- Pytest
- pytest-cov

## Project Structure

```text
api_ingestion_project/
│
├── data/
│   ├── raw/
│   │   └── users.json
│   └── processed/
│       ├── users.csv
│       └── users.db
│
├── logs/
│
├── src/
│   ├── __init__.py
│   ├── extractor.py
│   ├── validator.py
│   ├── transformer.py
│   ├── storage.py
│   ├── pipeline.py
│   └── logger.py
│
├── tests/
│   ├── test_config.py
│   ├── test_extractor.py
│   ├── test_pipeline.py
│   ├── test_storage.py
│   ├── test_transformer.py
│   └── test_validator.py
│
├── config.py
├── main.py
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Ahmad02043/api-ingestion-project.git

cd api-ingestion-project
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

## Configuration

The application uses environment variables to manage configuration settings.

Create a `.env` file in the project root directory:

```env
API_URL=https://jsonplaceholder.typicode.com/users
PAGE_SIZE=10
MAX_RETRIES=3
INITIAL_RETRY_DELAY=2
```

### Configuration Variables

| Variable            | Description                       | Default                        |
| ------------------- | --------------------------------- | ------------------------------ |
| API_URL             | REST API endpoint                 | JSONPlaceholder users endpoint |
| PAGE_SIZE           | Number of records per API request | 10                             |
| MAX_RETRIES         | Maximum API request attempts      | 3                              |
| INITIAL_RETRY_DELAY | Initial retry delay in seconds    | 2                              |

Configuration values are loaded through `python-dotenv` and centralized in `config.py`.

The application validates configuration values and raises clear errors when invalid values are provided.

**Note:** The `.env` file contains local configuration and should not be committed to Git.

## Running the Application

Run the complete ingestion pipeline:

```bash
python main.py
```

The application executes the following stages:

1. Extract data from the REST API.
2. Store the raw API response as JSON.
3. Validate records using Pydantic.
4. Transform validated records.
5. Convert transformed records into a Pandas DataFrame.
6. Clean missing values and remove duplicates.
7. Validate the final DataFrame.
8. Save processed records as CSV.
9. Store records in SQLite using UPSERT operations.

## Data Storage

The pipeline stores data in three formats:

| Format | Location                   | Purpose                         |
| ------ | -------------------------- | ------------------------------- |
| JSON   | `data/raw/users.json`      | Raw API response                |
| CSV    | `data/processed/users.csv` | Transformed and cleaned records |
| SQLite | `data/processed/users.db`  | Structured relational storage   |

## Error Handling and Logging

The extraction module implements:

- Request timeout handling
- Connection error handling
- HTTP error handling
- Retry mechanism
- Exponential backoff
- Retry-After header support for HTTP 429 responses

Application logs provide information about extraction, validation, transformation, storage, and pipeline execution.

## Automated Testing

Run the complete test suite:

```bash
python -m pytest -v
```

Run tests with coverage:

```bash
python -m pytest --cov=src --cov-report=term-missing
```

Run configuration tests separately:

```bash
python -m pytest tests/test_config.py -v
```

## Current Project Status

The project currently includes API extraction, validation, transformation, multiple storage formats, reliability mechanisms, pagination, logging, automated testing, and centralized configuration management.

## Future Improvements

- Support additional API data sources
- Add scheduled ingestion
- Implement incremental data loading
- Introduce data quality reporting
- Add Docker-based deployment
- Implement CI/CD automation
