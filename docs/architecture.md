# Architecture

CLI -> JSON rules -> SQLite or SQLAlchemy connection -> scalar assertion engine -> JSON/HTML reports.

Tests use isolated synthetic databases. Migration test adds a column and checks existing data. External SQL dialects require custom rule files and a read-only account. Do not run on production without authorization and resource limits.
