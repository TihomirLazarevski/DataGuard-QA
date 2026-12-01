import argparse, json, html, os
from pathlib import Path
from contextlib import closing
from .engine import connect, validate

def main():
    p=argparse.ArgumentParser(description='Run SQL assertions using trusted rule files')
    p.add_argument('database'); p.add_argument('rules'); p.add_argument('--output',default='reports'); p.add_argument('--url-env',action='store_true',help='database argument is environment variable containing SQLAlchemy URL')
    a=p.parse_args(); rules=json.loads(Path(a.rules).read_text(encoding='utf-8'))
    if not isinstance(rules,list) or not rules: p.error('Rules must be a nonempty list')
    if a.url_env:
        from sqlalchemy import create_engine
        engine=create_engine(os.environ[a.database]);
        try:
            with engine.connect() as db: results=validate(db,rules)
        finally: engine.dispose()
    else:
        with closing(connect(a.database)) as db: results=validate(db,rules)
    out=Path(a.output); out.mkdir(parents=True,exist_ok=True)
    (out/'results.json').write_text(json.dumps(results,indent=2,default=str),encoding='utf-8')
    passed=sum(r['passed'] for r in results)
    rows=''.join(f'<tr class="{"pass" if r["passed"] else "fail"}"><td>{html.escape(r["name"])}</td><td>{"PASS" if r["passed"] else "FAIL"}</td><td>{html.escape(str(r.get("actual",r.get("error"))))}</td><td>{html.escape(str(r["expected"]))}</td><td>{r["duration_ms"]}</td></tr>' for r in results)
    (out/'results.html').write_text(f'''<!doctype html><html lang="en"><meta charset="utf-8"><title>DataGuard QA</title><style>body{{font:16px system-ui;background:#f1f5f9;color:#172b42;margin:5%}}table{{width:100%;border-collapse:collapse;background:white}}td,th{{padding:12px;text-align:left;border-bottom:1px solid #ddd}}.pass td:nth-child(2){{color:green}}.fail td:nth-child(2){{color:red}}</style><h1>DataGuard QA</h1><h2>{passed}/{len(results)} checks passed</h2><progress value="{passed}" max="{len(results)}"></progress><p><label><input type="checkbox" onchange="document.querySelectorAll('.pass').forEach(r=>r.hidden=this.checked)"> Show failures only</label></p><table><thead><tr><th>Rule</th><th>Status</th><th>Actual</th><th>Expected</th><th>Milliseconds</th></tr></thead><tbody>{rows}</tbody></table></html>''',encoding='utf-8')
    print(f'{passed}/{len(results)} passed'); return int(passed!=len(results))
if __name__=='__main__': raise SystemExit(main())
