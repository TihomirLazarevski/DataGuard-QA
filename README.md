<div align="center">

# DataGuard QA

### Database Testing & Data Quality Automation Toolkit

**Professional Edition | Open Source | Windows Desktop Application**

[![Release](https://img.shields.io/github/v/release/TihomirLazarevski/DataGuard-QA?color=blue)](https://github.com/TihomirLazarevski/DataGuard-QA/releases/latest)
[![CI](https://github.com/TihomirLazarevski/DataGuard-QA/actions/workflows/ci.yml/badge.svg)](https://github.com/TihomirLazarevski/DataGuard-QA/actions)
[![Windows Build](https://github.com/TihomirLazarevski/DataGuard-QA/actions/workflows/windows-build.yml/badge.svg)](https://github.com/TihomirLazarevski/DataGuard-QA/actions)
![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-108%20Passed-brightgreen)
![License](https://img.shields.io/badge/License-MIT-green)
![Platform](https://img.shields.io/badge/Platform-Windows-blue)
![Status](https://img.shields.io/badge/Status-Active-success)

An open-source database quality engineering toolkit designed for QA engineers, software developers and test automation professionals.

[![Download](https://img.shields.io/badge/DOWNLOAD-WINDOWS%20APPLICATION-0078D4?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/TihomirLazarevski/DataGuard-QA/releases/latest)

[Features](#key-features) | [Installation](#installation) | [Architecture](#architecture) | [Documentation](#custom-validation-rules) | [Roadmap](#roadmap)

</div>

---

## Project Overview

DataGuard QA simplifies database testing by combining automated SQL validation, data integrity checks, schema analysis and reporting within a single toolkit.

The project provides both a graphical desktop application and a command-line interface, allowing engineers to perform exploratory database testing and integrate automated validations into existing QA workflows.

## Application Screenshots

### Clean Database Validation

Successful execution of database quality checks against a clean synthetic dataset.

![Clean Database Dashboard](docs/screenshots/dashboard.png)

### Defect Detection

Database validation against a synthetic dataset containing intentional data quality issues.

![Faulty Database Dashboard](docs/screenshots/dashboard-faulty.png)

### SQL Query Editor

SQL execution with joins, aggregation, grouping and sorting.

![SQL Editor](docs/screenshots/sql-editor.png)

### Custom Test Suites

Reusable JSON-based SQL validation rules.

![Test Suites](docs/screenshots/test-suites.png)

### Database Schema Inspection

Database tables, columns and data type inspection.

![Schema Inspection](docs/screenshots/schema.png)

---

## Key Features

| Feature | Description |
|---|---|
| SQL Validation | Execute configurable SQL assertions |
| Data Integrity | Identify missing, inconsistent and orphaned records |
| Schema Inspection | Explore database tables and structures |
| Schema Comparison | Compare SQLite database schemas |
| Query Editor | Execute read-only SQLite queries |
| Custom Test Suites | Create reusable JSON validation rules |
| Performance Checks | Validate query execution latency |
| Validation Dashboard | Review test results and execution status |
| Execution History | Store and review previous local test runs |
| Reporting | Export HTML, JSON, CSV and PDF reports |
| Demo Databases | Generate clean and faulty synthetic datasets |
| Desktop Interface | Dark and light themes |
| CI/CD | Automated tests and Windows executable builds |
| CLI | Execute validation suites from the terminal |

## Supported Databases

| Database | Support | Status |
|---|---|---|
| SQLite | Native | Tested |
| PostgreSQL | SQLAlchemy | Experimental |
| MySQL | SQLAlchemy | Experimental |
| Microsoft SQL Server | SQLAlchemy / ODBC | Experimental |

External database integrations require additional live-server validation.

## Installation

### Option 1: Windows Desktop Application

1. Visit the [latest release](https://github.com/TihomirLazarevski/DataGuard-QA/releases/latest).
2. Download `DataGuard-QA.exe`.
3. Launch the application.
4. Open Connections and generate a demo database.
5. Open Test Suites and execute the validation rules.

No separate Python installation is required.

The executable is currently unsigned. Follow your organization's application security policies.

### Option 2: Run from Source

Requirements:

- Python 3.11 or newer recommended
- Git
- Tkinter for the desktop interface

```powershell
git clone https://github.com/TihomirLazarevski/DataGuard-QA.git
cd DataGuard-QA

python -m venv .venv

.\.venv\Scripts\python -m pip install -r requirements.txt

.\.venv\Scripts\python launch.py
```

Install `reportlab` if PDF export is unavailable.

### Option 3: Command-Line Interface

```powershell
.\.venv\Scripts\python -m dataguard.demo demo.db

.\.venv\Scripts\python -m dataguard demo.db rules.json
```

Open `reports/results.html` to review the generated report.

Demo creation refuses to overwrite an existing database. The CLI returns exit code 1 when any validation rule fails.

## Architecture

```mermaid
flowchart TD
    A[QA Engineer] --> B[Desktop GUI]
    A --> C[Command Line Interface]
    B --> D[Validation Engine]
    C --> D
    E[JSON Test Suites] --> D
    D --> F[Database Connection Layer]
    F --> G[SQLite]
    F --> H[PostgreSQL - Experimental]
    F --> I[MySQL - Experimental]
    F --> J[SQL Server - Experimental]
    D --> K[Validation Results]
    K --> L[Reports]
    K --> M[Desktop Dashboard]
    M --> N[Local Execution History]
    L --> O[HTML / JSON / CSV / PDF]
```

## Custom Validation Rules

DataGuard QA uses JSON-based rules to define reusable database assertions.

```json
[
  {
    "name": "No orphan orders",
    "sql": "SELECT COUNT(*) FROM orders o LEFT JOIN customers c ON c.id = o.customer_id WHERE c.id IS NULL",
    "expected": 0,
    "operator": "eq"
  },
  {
    "name": "Customers exist",
    "sql": "SELECT COUNT(*) FROM customers",
    "expected": 0,
    "operator": "gt",
    "max_ms": 500
  }
]
```

Each trusted SQL query must return exactly one row and one column.

### Supported Operators

| Operator | Meaning |
|---|---|
| eq | Equal |
| ne | Not equal |
| lt | Less than |
| le | Less than or equal |
| gt | Greater than |
| ge | Greater than or equal |

The optional `max_ms` property defines an execution and fetching latency budget. It is not a server-side query timeout.

## Demo Environment

The application includes synthetic demo database generation.

- 1,000 customer records
- 3,000 order records
- Clean dataset
- Faulty dataset
- Reusable validation rules

The demo environment allows users to explore database testing without connecting to production systems.

## External Database Integrations

External adapters are experimental.

Install the integration dependencies:

```powershell
python -m pip install -r requirements-integrations.txt
```

Configure the `DATAGUARD_URL` environment variable securely using a SQLAlchemy connection URL.

Supported URL formats:

- `postgresql+psycopg://...`
- `mysql+pymysql://...`
- `mssql+pyodbc://...`

Execute external validation rules:

```powershell
python -m dataguard DATAGUARD_URL rules.external.json --url-env
```

SQL Server requires a separately installed ODBC driver. Use database-specific SQL rules and never commit connection credentials.

## Quality Assurance

| Validation | Result |
|---|---|
| Local automated tests | 108 passed |
| Demo SQL checks | 10 passed in earlier baseline |
| GitHub Actions CI | Passed |
| Windows executable build | Passed |
| External database integration tests | Pending |

The automated test count includes parameterized cases and data roundtrip checks, not 108 distinct business scenarios.

Run the automated test suite:

```powershell
python -m pytest -v
```

## CI/CD Pipeline

GitHub Actions provides automated testing and Windows application packaging.

```mermaid
flowchart LR
    A[Git Push] --> B[GitHub Actions]
    B --> C[Install Dependencies]
    C --> D[Automated Tests]
    D --> E[Validation Reports]
    F[Windows Build Workflow] --> G[Automated Tests]
    G --> H[PyInstaller Build]
    H --> I[Windows Artifact]
    I --> J[Manual Release Publication]
```

The Windows executable can also be built locally using `build-windows.bat`.

## Additional Tooling

### Robot Framework

Generate `demo.db` before executing:

```powershell
python -m robot robot/
```

### Allure Reporting

```powershell
python -m pytest --alluredir=reports/allure
```

The Allure CLI is required to render the report.

### Docker

```powershell
docker build -t dataguard-qa .
docker run --rm dataguard-qa
```

Robot Framework, Allure and Docker workflows require additional environment-specific verification.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application |
| Tkinter | Desktop interface |
| SQLite | Local database testing |
| SQLAlchemy | External database connectivity |
| Pytest | Automated testing |
| Robot Framework | Optional test automation |
| ReportLab | PDF reporting |
| PyInstaller | Windows packaging |
| Docker | Containerized execution |
| GitHub Actions | Continuous integration |

## Security and Responsible Usage

- Use only authorized databases.
- Use dedicated least-privilege, read-only credentials.
- Never commit passwords or connection strings.
- Never execute untrusted SQL rule files.
- Use synthetic data for public demonstrations.
- Reports may contain sensitive actual and expected values.
- Local execution history is stored under `~/.dataguard`.
- Remote connection URLs are not persisted by the GUI.
- SQL prefix validation is not a security sandbox.
- Use bounded queries because GUI execution is synchronous.

## Roadmap

- [x] Core SQL validation engine
- [x] JSON-based validation rules
- [x] SQLite database support
- [x] Synthetic demo databases
- [x] Automated reporting
- [x] Desktop application
- [x] Schema inspection and comparison
- [x] Execution history
- [x] Dark and light themes
- [x] Automated Windows builds
- [x] Public GitHub release
- [ ] Live PostgreSQL integration testing
- [ ] Live MySQL integration testing
- [ ] Live SQL Server integration testing
- [ ] Stored procedure validation
- [ ] API-to-database validation
- [ ] Scheduled database monitoring
- [ ] Expanded performance testing
- [ ] Data migration validation
- [ ] Cross-database data comparison
- [ ] Digitally signed Windows executable

## Contributing

Contributions, bug reports and feature requests are welcome.

Please use synthetic data when reporting issues and never include sensitive database information.

[Open an Issue](https://github.com/TihomirLazarevski/DataGuard-QA/issues)

## Author & Maintainer

**Tihomir Lazarevski**

QA Engineer | Test Automation | Database Testing | API Security

[![GitHub](https://img.shields.io/badge/GitHub-TihomirLazarevski-181717?logo=github)](https://github.com/TihomirLazarevski)
[![Email](https://img.shields.io/badge/Email-Contact%20Maintainer-EA4335?logo=gmail&logoColor=white)](mailto:tihecot@gmail.com)

## License

DataGuard QA is released under the [MIT License](LICENSE).

---

<div align="center">

**DataGuard QA - Bringing Quality Engineering to the Data Layer**

Copyright 2026 Tihomir Lazarevski

If you find this project useful, consider giving it a star.

</div>

