import json, sqlite3
from pathlib import Path
from contextlib import closing
import pytest
from dataguard.demo import create
from dataguard.engine import connect, validate
RULES = json.loads((Path(__file__).resolve().parents[1]/'rules.json').read_text())
@pytest.fixture
def database(tmp_path):
    path = tmp_path/'demo.db'; create(path)
    with closing(connect(path)) as db:
        yield db
@pytest.mark.parametrize('rule', RULES, ids=[r['name'] for r in RULES])
def test_rule(database, rule):
    assert validate(database,[rule])[0]['passed']
def test_mismatch(database):
    assert not validate(database,[dict(name='bad',sql='SELECT 1',expected=2)])[0]['passed']
def test_invalid_sql(database):
    assert 'error' in validate(database,[dict(name='bad',sql='SELECT * FROM missing',expected=0)])[0]
def test_read_only(database):
    with pytest.raises(sqlite3.OperationalError):
        database.execute('DELETE FROM customers')
