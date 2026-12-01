import sqlite3
import pytest

from dataguard.engine import connect, validate
from dataguard.pro import demo, query


@pytest.fixture
def db(tmp_path):
    path = tmp_path / "regression.db"
    demo(path)
    connection = connect(path)
    try:
        yield connection
    finally:
        connection.close()


@pytest.mark.parametrize("sql", [
    "SELECT COUNT(*) FROM customers",
    "SELECT\nCOUNT(*) FROM customers",
    "SELECT\tCOUNT(*) FROM customers",
    "select count(*) from customers",
    "  SELECT COUNT(*) FROM customers",
    "SELECT COUNT(*) FROM customers;",
    "SELECT\nCOUNT(*)\nFROM customers;",
    "WITH\nc AS (SELECT * FROM customers) SELECT COUNT(*) FROM c",
])
def test_sql_editor_valid_queries(db, sql):
    columns, rows = query(db, sql)
    assert len(columns) == 1
    assert rows[0][0] == 1000


@pytest.mark.parametrize("sql", [
    "SELECT\nCOUNT(*) FROM customers",
    "SELECT\tCOUNT(*) FROM customers",
    "select count(*) from customers;",
    "WITH\nc AS (SELECT * FROM customers) SELECT COUNT(*) FROM c",
])
def test_validation_engine_valid_queries(db, sql):
    results = validate(db, [{
        "name": "Customer count",
        "sql": sql,
        "expected": 1000,
    }])
    assert results[0]["passed"] is True


@pytest.mark.parametrize("sql", [
    "DELETE FROM customers",
    "DROP TABLE customers",
    "UPDATE customers SET email = NULL",
    "INSERT INTO customers VALUES (9999, 'test@example.test')",
    "CREATE TABLE unauthorized(id INTEGER)",
    "SELECTED * FROM customers",
])
def test_sql_editor_rejects_unsupported_queries(db, sql):
    with pytest.raises(ValueError):
        query(db, sql)


def test_multiple_statements_rejected(db):
    with pytest.raises(sqlite3.Error):
        query(db, "SELECT 1; SELECT 2")


def test_cte_cannot_modify_readonly_database(db):
    with pytest.raises(sqlite3.Error):
        query(db, "WITH c AS (SELECT 1) DELETE FROM customers")

    _, rows = query(db, "SELECT COUNT(*) FROM customers")
    assert rows[0][0] == 1000
