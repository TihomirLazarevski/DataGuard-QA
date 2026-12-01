# DataGuard QA

Database testing and data quality automation toolkit by Tihomir Lazarevski.

![CI](https://github.com/TihomirLazarevski/DataGuard-QA/actions/workflows/ci.yml/badge.svg)

## Quick start (Python 3.11+)

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m pytest -q
.\.venv\Scripts\python -m dataguard.demo demo.db
.\.venv\Scripts\python -m dataguard demo.db rules.json
```

Open `reports/results.html` in a browser. Demo creation refuses to overwrite an existing database. The CLI exits 1 when any rule fails. JSON and HTML reports contain actual and expected values; use synthetic or non-sensitive values.

## Rules

Each JSON rule has a name, trusted SQL query returning exactly one row and column, expected value, optional operator (eq, ne, lt, le, gt, ge), and optional max_ms latency budget. Example:

```json
[{"name":"No orphan orders","sql":"SELECT COUNT(*) FROM orders o LEFT JOIN customers c ON c.id=o.customer_id WHERE c.id IS NULL","expected":0}]
```

SQLite uses a read-only connection. For other engines use a dedicated least-privilege read-only account; the SQL prefix check is not a security sandbox. Never accept untrusted rule files. Latency budgets measure execution and fetching, not server-side query timeout.

## External database adapters (experimental)

Install `requirements-integrations.txt` and configure an environment variable `DATAGUARD_URL` with a SQLAlchemy connection URL. Do not commit credentials. SQL Server also requires a system ODBC driver. Use engine-specific rules (the supplied demo rules are SQLite-specific).

```powershell
python -m dataguard DATAGUARD_URL rules.external.json --url-env
```

URL formats: `postgresql+psycopg://...`, `mysql+pymysql://...`, `mssql+pyodbc://...`. External servers have not been integration-tested.

## Optional tooling

- Robot Framework: create demo.db first, then `python -m robot robot/`.
- Allure: `python -m pytest --alluredir=reports/allure`; install Allure CLI separately to render.
- Docker: `docker build -t dataguard-qa .` then `docker run --rm dataguard-qa`.
- GitHub Actions: runs tests and uploads reports on push and pull request.

## Validation status

103 local pytest cases and 10 demo SQL checks passed. Parameterized cases include numeric assertions and data roundtrips; they are not 103 distinct business scenarios. External database drivers, Robot, Allure, Docker and hosted CI are not verified here. Stored procedure, API-to-database and live monitoring modules remain future work. HTML report is a static interactive report, not a live dashboard.

MIT license; retain the existing repository LICENSE.

## Professional Edition 2.0

**Author and maintainer:** Tihomir Lazarevski — tihecot@gmail.com. MIT licensed. Developed with AI assistance.

Run `python launch.py` (Tkinter is included with standard Windows Python). The desktop UI offers connection configuration, a read-only SQLite query editor, JSON rule editing, validation dashboard, schema inspection/comparison, local run history and HTML/CSV/JSON/PDF export. Install `reportlab` for PDF export. Generate a clean or faulty synthetic demo using Connections, then run Test Suites. The demo has 1,000 customers and 3,000 orders. History is stored under `~/.dataguard` and may contain sensitive query results; use synthetic data for public demos. Remote URLs are not persisted; use least-privilege read-only credentials. Remote SQL execution is not a security sandbox. The GUI runs queries synchronously; use bounded queries on small datasets. Remote adapters, GUI interaction, Windows packaging and GitHub CI require environment-specific verification. `build-windows.bat` builds an executable locally; no prebuilt executable is supplied. SQL Server requires a separately installed ODBC driver. The original CLI and rules remain available.
