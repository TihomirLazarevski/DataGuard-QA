from dataguard.pro import *
import pytest
@pytest.mark.parametrize('dirty,expected',[(False,4),(True,0)])
def test_demo(tmp_path,dirty,expected):
    p=tmp_path/'demo.db'; demo(p,dirty)
    with database(p) as db:
        r=validate(db,demo_rules()); assert sum(x['passed'] for x in r)==expected
        assert len(query(db,'SELECT * FROM customers')[1])==500
        assert 'customers' in schema(db)
        with pytest.raises(Exception): query(db,'DELETE FROM customers')
    h=tmp_path/'history.db'; save_run(h,r); assert history(h)[0][2]==r
    for ext in ['json','csv','html']:
        f=tmp_path/f'report.{ext}'; export(f,r); assert f.stat().st_size>0

def test_compare(): assert compare({'a':1},{'a':2})=={'a':{'left':1,'right':2}}
def test_no_overwrite(tmp_path):
    p=tmp_path/'demo.db'; demo(p)
    with pytest.raises(FileExistsError): demo(p)
def test_pdf(tmp_path):
    pytest.importorskip('reportlab'); p=tmp_path/'report.pdf'; export(p,[{'name':'test','passed':True}]); assert p.read_bytes().startswith(b'%PDF')
