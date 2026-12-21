"""Finite transport-independent operational failures."""
class BackendError(RuntimeError):
    def __init__(self,code):
        self.code=code if code in ('UNAUTHENTICATED','FORBIDDEN','NOT_FOUND','CONFLICT','INVALID','RIGHTS_EXPIRED','QUOTA','UNAVAILABLE') else 'UNAVAILABLE'
        super().__init__(self.code)
def checked(row):
    if not isinstance(row,dict):raise BackendError('UNAVAILABLE')
    if row.get('error'):raise BackendError(row['error'])
    return row
