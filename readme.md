# ContractGuard – API Contract Drift Detector

ContractGuard is a Python-based tool that detects changes between two versions of an API specification and identifies potentially breaking changes.

It compares OpenAPI specifications in YAML format, analyzes endpoint and schema differences, classifies breaking changes by severity, and generates a structured JSON report.

## Features

- **API Specification Parsing:** Loads OpenAPI specifications from YAML files.
- **Endpoint Extraction:** Extracts HTTP methods, paths, parameters, request bodies, responses, and other endpoint details.
- **Endpoint Comparison:** Identifies added, removed, and modified endpoints.
- **Breaking Change Detection:** Detects potentially incompatible API changes, including:
  - Endpoint removal
  - Response status code removal
  - Parameter removal
  - Parameter becoming required
  - Parameter schema changes
  - Request body removal
  - Request body becoming required
  - Request body property removal
  - Request body property becoming required
  - Response property removal
  - Response property type changes
  - Schema and format changes
  - Security requirement changes
- **Severity Classification:** Categorizes detected breaking changes as High, Medium, or Low.
- **JSON Report Generation:** Exports analysis results into a structured JSON file.
- **Automated Testing:** Includes unit tests using pytest.

## Tech Stack

- Python 3.12
- PyYAML
- pytest
- OpenAPI
- JSON

## Project Structure

```text
contractguard/
│
├── contractguard/
│   ├── __init__.py
│   └── parser/
│       ├── __init__.py
│       ├── loader.py
│       ├── normalizer.py
│       ├── extractor.py
│       ├── comparator.py
│       ├── reporter.py
│       └── exporter.py
│
├── examples/
│   ├── old_api.yaml
│   └── new_api.yaml
│
├── tests/
│   ├── test_empty_paths.py
│   ├── test_extractor.py
│   ├── test_comparator.py
│   ├── test_breaking_changes.py
│   ├── test_reporter.py
│   └── test_exporter.py
│
├── reports/
│   └── contractguard_report.json
│
├── main.py
├── requirements.txt
└── README.md
```

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/jeevesh47/ContractGuard.git
cd contractguard
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

**Windows PowerShell:**

```powershell
.venv\Scripts\Activate.ps1
```

**Linux/macOS:**

```bash
source .venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

## Usage

ContractGuard compares an older API specification with a newer version.

### 1. Add API specifications

Place your YAML files inside the `examples/` directory:

- `old_api.yaml` – Previous API specification.
- `new_api.yaml` – Updated API specification.

Both files should contain valid OpenAPI specifications.

### 2. Run ContractGuard

From the project root, execute:

```bash
python main.py
```

### 3. View the analysis

ContractGuard analyzes both specifications and displays a summary in the terminal.

Example output:

```text
ContractGuard analysis completed!
-----------------------------------
API: User Management API
Version: 2.0.0
Total endpoints: 2
Added: 1
Removed: 0
Modified: 1
Breaking changes: 2

Severity breakdown:
High: 1
Medium: 1
Low: 0

Report saved to: reports/contractguard_report.json
```

*The values above are illustrative; actual results depend on the input specifications.*

### 4. View the JSON report

The detailed analysis is saved to:

```text
reports/contractguard_report.json
```

The report contains:

- Summary of endpoint changes
- Added endpoints
- Removed endpoints
- Modified endpoints
- Detected breaking changes
- Severity breakdown

## Running Tests

ContractGuard uses pytest for automated testing.

Run the complete test suite:

```bash
python -m pytest -v
```

The tests cover endpoint extraction, comparison logic, breaking change detection, report generation, and JSON export.

## How It Works

```text
Old OpenAPI Specification
            |
            v
      Load Specification
            |
            v
New OpenAPI Specification
            |
            v
      Load Specification
            |
            v
   Normalize and Validate
            |
            v
     Extract Endpoints
            |
            v
    Compare API Endpoints
            |
            v
  Detect Breaking Changes
            |
            v
    Classify by Severity
            |
            v
     Generate JSON Report
```

## Future Improvements

- Support for additional OpenAPI schema structures.
- More comprehensive compatibility analysis.
- HTML report generation.
- Command-line arguments for custom input and output paths.
- CI/CD integration for automated API compatibility checks.

## Author

Developed as a Python project to explore API specification analysis, schema comparison, and automated breaking change detection.

---

**ContractGuard – Detect API contract changes before they become integration problems.**