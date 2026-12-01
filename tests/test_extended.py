import pytest, sqlite3
from dataguard.engine import validate, connect
from dataguard.demo import create
@pytest.fixture
def db(tmp_path):
    p=tmp_path/'demo.db'; create(p); c=connect(p); yield c; c.close()
@pytest.mark.parametrize('n',range(1,51))
def test_numeric_assertions(db,n):
    assert validate(db,[{'name':'numeric','sql':f'SELECT {n} * 2','expected':n*2}])[0]['passed']
@pytest.mark.parametrize('op,expected,passed',[('eq',1,True),('ne',2,True),('lt',2,True),('le',1,True),('gt',0,True),('ge',1,True),('eq',2,False),('gt',2,False)])
def test_operators(db,op,expected,passed):
    assert validate(db,[dict(name='operator',sql='SELECT 1',expected=expected,operator=op)])[0]['passed']==passed
@pytest.mark.parametrize('sql',['SELECT id FROM customers','SELECT 1,2','SELECT id FROM customers WHERE 1=0','DELETE FROM customers','PRAGMA query_only=OFF','SELECT * FROM missing'])
def test_invalid(db,sql):
    assert not validate(db,[dict(name='invalid',sql=sql,expected=1)])[0]['passed']
def test_migration(tmp_path):
    p=tmp_path/'migration.db'; create(p)
    with sqlite3.connect(p) as c:
        c.execute('ALTER TABLE customers ADD COLUMN active INTEGER DEFAULT 1')
        assert c.execute('SELECT COUNT(*) FROM customers WHERE active=1').fetchone()[0]==2
        assert c.execute('SELECT SUM(amount) FROM orders').fetchone()[0]==300
@pytest.mark.parametrize('n',range(1,26))
def test_data_roundtrip(n):
    with sqlite3.connect(':memory:') as c:
        c.execute('CREATE TABLE sample(id INTEGER PRIMARY KEY, amount INTEGER CHECK(amount>=0))')
        c.execute('INSERT INTO sample VALUES (?,?)',(n,n*100))
        assert c.execute('SELECT amount FROM sample WHERE id=?',(n,)).fetchone()[0]==n*100
