"""Reconcile an isolated restore against the live paused deletion authority."""
import argparse
import hashlib
import json
import os
from pathlib import Path
from sqlalchemy import create_engine,text

MIGRATION='0019_internal_pilot'

def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def seal(value):return {**value,'sha256':digest(value)}
def validate_journal(journal,expected_watermark,pilot_id):
    if not isinstance(journal,dict):raise ValueError('Missing current registry')
    body={k:v for k,v in journal.items() if k!='sha256'}
    if journal.get('sha256')!=digest(body):raise ValueError('Registry integrity mismatch')
    if journal.get('watermark')!=expected_watermark or journal.get('pilot_id')!=pilot_id:raise ValueError('Registry freshness or pilot mismatch')
    if journal.get('migration')!=MIGRATION:raise ValueError('Migration mismatch')
    return body

def snapshot(c):
    state=c.exec_driver_sql('SELECT pilot_id::text,state,epoch FROM pilot_state WHERE singleton FOR UPDATE').mappings().one()
    if state['state']!='PAUSED':raise ValueError('Current authority must be paused')
    events=[dict(r) for r in c.exec_driver_sql("SELECT sequence,action,subject FROM pilot_events WHERE action IN ('DELETE_CASE','REVOKE_PRINCIPAL') ORDER BY sequence").mappings()]
    watermark=c.exec_driver_sql('SELECT coalesce(max(sequence),0) FROM pilot_events').scalar_one()
    migration=c.exec_driver_sql('SELECT version_num FROM alembic_version').scalar_one()
    return seal(dict(pilot_id=state['pilot_id'],epoch=state['epoch'],watermark=watermark,events=events,migration=migration))

def export_journal(source,path):
    with source.begin() as c:journal=snapshot(c)
    Path(path).write_text(json.dumps(journal,indent=2)+'\n',encoding='utf8')
    return journal

def reconcile_pilot_restore(source,target,journal,expected_watermark):
    if source.url.database==target.url.database:raise ValueError('Restore must use a different database')
    if not target.url.database.startswith('eng01_verify_test_restore_'):raise ValueError('Owned restore database required')
    # Source row lock blocks new deletion/revocation events during reconciliation.
    with source.begin() as current:
        current.exec_driver_sql("SET LOCAL statement_timeout='10s'")
        live=snapshot(current)
        validate_journal(journal,expected_watermark,live['pilot_id'])
        if journal!=live:raise ValueError('Registry no longer current')
        with target.begin() as c:
            state=c.exec_driver_sql('SELECT pilot_id::text FROM pilot_state WHERE singleton FOR UPDATE').scalar_one()
            if state!=live['pilot_id']:raise ValueError('Restore pilot mismatch')
            if c.exec_driver_sql('SELECT version_num FROM alembic_version').scalar_one()!=MIGRATION:raise ValueError('Restore migration mismatch')
            c.exec_driver_sql("UPDATE pilot_state SET state='PAUSED',epoch=epoch+1,valid_until=clock_timestamp(),reason_code='RESTORE_REVIEW'")
            for event in live['events']:
                if event['action']=='DELETE_CASE':
                    c.execute(text("DELETE FROM analysis_requests WHERE encode(sha256(convert_to(request_id,'UTF8')),'hex')=:id"),{'id':event['subject']})
                else:c.execute(text('UPDATE case_principals SET revoked=true WHERE principal_id=CAST(:id AS uuid)'),{'id':event['subject']})
            for event in live['events']:
                if event['action']=='DELETE_CASE':
                    assert not c.execute(text("SELECT 1 FROM analysis_requests WHERE encode(sha256(convert_to(request_id,'UTF8')),'hex')=:id"),{'id':event['subject']}).first()
            return dict(status='READY',state='PAUSED',watermark=live['watermark'],journal_sha256=live['sha256'],production_eligible=False)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--journal',type=Path,required=True);p.add_argument('--watermark',type=int,required=True)
    args=p.parse_args()
    source=create_engine(os.environ['ENG01_PILOT_AUTHORITY_URL'],hide_parameters=True)
    target=create_engine(os.environ['ENG01_PILOT_RESTORE_URL'],hide_parameters=True)
    try:print(json.dumps(reconcile_pilot_restore(source,target,json.loads(args.journal.read_text('utf8')),args.watermark)))
    finally:source.dispose();target.dispose()
if __name__=='__main__':main()
