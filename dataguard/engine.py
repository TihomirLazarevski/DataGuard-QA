import sqlite3, time, re
from pathlib import Path

def connect(path):
    db = sqlite3.connect(Path(path).resolve().as_uri() + '?mode=ro', uri=True)
    db.execute('PRAGMA query_only=ON')
    db.set_authorizer(lambda action,*args: sqlite3.SQLITE_DENY if action in (sqlite3.SQLITE_ATTACH,sqlite3.SQLITE_DETACH) or (action == sqlite3.SQLITE_PRAGMA and args[0] not in ('table_info','foreign_key_check')) else sqlite3.SQLITE_OK)
    return db

def validate(db, rules):
    results=[]
    for rule in rules:
        start=time.perf_counter()
        result={'name':rule['name'],'expected':rule['expected']}
        try:
            sql=rule['sql']; op=rule.get('operator','eq')
            if not re.match(r'^\s*(SELECT|WITH)\b', sql, re.IGNORECASE):
                raise ValueError('Only SELECT or WITH queries are supported')
            if hasattr(db,'exec_driver_sql'):
                cursor=db.exec_driver_sql(sql)
            else:
                cursor=db.execute(sql)
            row=cursor.fetchone()
            if row is None or len(row)!=1 or cursor.fetchone() is not None:
                raise ValueError('Expected exactly one row and one column')
            actual=row[0]; expected=rule['expected']
            import operator
            passed={'eq':operator.eq,'ne':operator.ne,'lt':operator.lt,'le':operator.le,'gt':operator.gt,'ge':operator.ge}[op](actual,expected)
            result.update(actual=actual,passed=bool(passed))
        except Exception as exc:
            result.update(passed=False,error=type(exc).__name__)
        result['duration_ms']=round((time.perf_counter()-start)*1000,3)
        if 'max_ms' in rule and result['duration_ms']>rule['max_ms']: result.update(passed=False,error='Latency budget exceeded')
        results.append(result)
    return results
