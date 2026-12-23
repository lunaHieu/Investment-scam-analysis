import pytest
from eng01.application.batch import parse_csv,export_csv
from eng01.application import BackendError
def test_csv_valid_bom_and_row_errors():
    rows=parse_csv('\ufeffrow_id,text,url\n1,hello,\n2,,\n'.encode())
    assert rows[0]['payload']['text']=='hello' and rows[1]['error_code']=='VALIDATION_ERROR'
@pytest.mark.parametrize('body',[b'x,text,url\n1,hi,\n',b'row_id,text,url\n1,a,\n1,b,\n',b'\xff',b'x'*1000001])
def test_invalid_files_rejected(body):
    with pytest.raises(BackendError):parse_csv(body)
def test_exact_row_boundary():
    head='row_id,text,url\n';body=''.join(f'{i},hello,\n' for i in range(100))
    assert len(parse_csv((head+body).encode()))==100
    with pytest.raises(BackendError):parse_csv((head+body+'extra,hello,\n').encode())
def test_export_formula_prefix_and_newlines_are_escaped():
    result=export_csv([{'row_id':' \t=SUM(1)','status':'COMPLETED','error_code':None,'result':{'request_id':'safe'}}])
    assert "' \t=SUM(1)" in result and result.startswith('row_id,status')

@pytest.mark.parametrize('prefix',['\u00a0','\ufeff','\u200b','\x7f'])
def test_export_cannot_hide_formula_behind_unicode_space_or_control(prefix):
    value=export_csv([{'row_id':prefix+'=1','status':'INVALID','error_code':None,'result':None}])
    assert "'"+prefix+'=1' in value
