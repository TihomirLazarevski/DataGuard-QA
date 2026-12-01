import sqlite3
from pathlib import Path

def create(path):
    path = Path(path)
    if path.exists():
        raise FileExistsError(path)
    with sqlite3.connect(path) as db:
        db.executescript('''CREATE TABLE customers(id INTEGER PRIMARY KEY, email TEXT NOT NULL UNIQUE);
        CREATE TABLE orders(id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL REFERENCES customers(id), amount INTEGER NOT NULL CHECK(amount >= 0));
        INSERT INTO customers VALUES (1,'alice@example.test'),(2,'bob@example.test');
        INSERT INTO orders VALUES (1,1,100),(2,2,200);''')

if __name__ == '__main__':
    import sys
    create(sys.argv[1] if len(sys.argv)>1 else 'demo.db')
