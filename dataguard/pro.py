"""Local dashboard services. Maintainer: Tihomir Lazarevski."""
import csv,json,sqlite3,html,datetime,re
from pathlib import Path
from contextlib import contextmanager,closing
from .engine import connect,validate
AUTHOR='Tihomir Lazarevski'
EMAIL='tihecot@gmail.com'
@contextmanager
def database(target,remote=False):
    if not remote:
        with closing(connect(target)) as db: yield db
    else:
        from sqlalchemy import create_engine
        engine=create_engine(target)
        try:
            with engine.connect() as db: yield db
        finally: engine.dispose()
def query(db,sql):
    if not re.match(r'^\s*(SELECT|WITH)\b', sql, re.IGNORECASE): raise ValueError('Use SELECT or WITH only')
    cur=db.exec_driver_sql(sql) if hasattr(db,'exec_driver_sql') else db.execute(sql)
    return list(cur.keys() if hasattr(cur,'keys') else [x[0] for x in cur.description]),cur.fetchmany(500)
def schema(db):
    if hasattr(db,'exec_driver_sql'):
        from sqlalchemy import inspect
        i=inspect(db); return {t:[(c['name'],str(c['type'])) for c in i.get_columns(t)] for t in i.get_table_names()}
    tables=db.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name").fetchall()
    return {t:[(r[1],r[2]) for r in db.execute('PRAGMA table_info('+ '"'+t.replace('"','""')+'"'+')')] for (t,) in tables}
def compare(a,b):
    return {k:{'left':a.get(k),'right':b.get(k)} for k in sorted(a.keys()|b.keys()) if a.get(k)!=b.get(k)}
def demo(path,dirty=False):
    if Path(path).exists(): raise FileExistsError(path)
    with sqlite3.connect(path) as db:
        db.executescript('CREATE TABLE customers(id INTEGER PRIMARY KEY,email TEXT); CREATE TABLE orders(id INTEGER PRIMARY KEY,customer_id INTEGER,amount INTEGER);')
        db.executemany('INSERT INTO customers VALUES (?,?)',[(i,f'user{i}@example.test') for i in range(1,1001)])
        db.executemany('INSERT INTO orders VALUES (?,?,?)',[(i,(i-1)%1000+1,100) for i in range(1,3001)])
        if dirty: db.executescript("UPDATE customers SET email=NULL WHERE id=1; UPDATE customers SET email='user3@example.test' WHERE id=2; UPDATE orders SET customer_id=99999,amount=-1 WHERE id=1;")
def demo_rules():
    return [{'name':n,'sql':s,'expected':0} for n,s in [('Null emails','SELECT count(*) FROM customers WHERE email IS NULL'),('Duplicate emails','SELECT count(*) FROM (SELECT email FROM customers GROUP BY email HAVING count(*)>1) d'),('Orphan orders','SELECT count(*) FROM orders o LEFT JOIN customers c ON c.id=o.customer_id WHERE c.id IS NULL'),('Negative amounts','SELECT count(*) FROM orders WHERE amount<0')]]
def save_run(path,results):
    with sqlite3.connect(path) as db:
        db.execute('CREATE TABLE IF NOT EXISTS runs(id INTEGER PRIMARY KEY,created TEXT,results TEXT)')
        db.execute('INSERT INTO runs(created,results) VALUES (?,?)',(datetime.datetime.now(datetime.timezone.utc).isoformat(),json.dumps(results,default=str)))
def history(path):
    if not Path(path).exists(): return []
    with sqlite3.connect(path) as db: return [(i,t,json.loads(r)) for i,t,r in db.execute('SELECT id,created,results FROM runs ORDER BY id DESC')]
def export(path,results):
    p=Path(path); ext=p.suffix.lower(); fields=['name','passed','actual','expected','duration_ms','error']
    if ext=='.json': p.write_text(json.dumps(results,indent=2,default=str),encoding='utf8')
    elif ext=='.csv':
        with p.open('w',newline='',encoding='utf8') as f:
            w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore'); w.writeheader(); w.writerows({k:("'"+v if isinstance(v,str) and v.startswith(('=','+','-','@','\t','\r')) else v) for k,v in r.items()} for r in results)
    elif ext=='.html':
        rows=''.join('<tr>'+''.join('<td>'+html.escape(str(r.get(k,'')))+'</td>' for k in fields)+'</tr>' for r in results)
        p.write_text('<!doctype html><meta charset=utf-8><title>DataGuard QA</title><style>body{font:16px system-ui;margin:5%;color:#183047}table{border-collapse:collapse;width:100%}td,th{padding:12px;border-bottom:1px solid #ddd;text-align:left}</style><h1>DataGuard QA | Validation report</h1><p>'+AUTHOR+'</p><h2>'+str(sum(r['passed'] for r in results))+'/'+str(len(results))+' passed</h2><table><tr>'+''.join('<th>'+k+'</th>' for k in fields)+'</tr>'+rows+'</table>',encoding='utf8')
    elif ext=='.pdf':
        from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer
        from reportlab.lib.styles import getSampleStyleSheet
        styles=getSampleStyleSheet(); story=[Paragraph('DataGuard QA — Validation report',styles['Title']),Paragraph(AUTHOR,styles['Normal'])]
        for r in results: story.extend([Spacer(1,8),Paragraph(html.escape(str(r['name']))+' — '+('PASS' if r['passed'] else 'FAIL'),styles['Heading3']),Paragraph(html.escape(str(r)),styles['BodyText'])])
        SimpleDocTemplate(str(p)).build(story)
    else: raise ValueError('Choose JSON, CSV, HTML or PDF')
