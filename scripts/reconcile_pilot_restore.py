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

def release_state(c):
    # Hold release/rights updates out of the short reconciliation transaction.
    c.exec_driver_sql('LOCK TABLE product_releases,knowledge_releases,knowledge_active_release,backend_case_bindings IN SHARE MODE')
    result={}
    for table in ('product_releases','knowledge_releases','knowledge_active_release'):
        rows=c.exec_driver_sql('SELECT to_jsonb(t) FROM '+table+' t ORDER BY to_jsonb(t)::text').scalars().all()
        result[table]=hashlib.sha256(json.dumps(rows,sort_keys=True,default=str).encode()).hexdigest()
    result['case_pins']={r[0]:r[1] for r in c.exec_driver_sql("SELECT encode(sha256(convert_to(request_id,'UTF8')),'hex'),binding FROM backend_case_bindings")}
    return result

def snapshot(c):
    state=c.exec_driver_sql('SELECT pilot_id::text,state,epoch FROM pilot_state WHERE singleton FOR UPDATE').mappings().one()
    if state['state']!='PAUSED':raise ValueError('Current authority must be paused')
    events=[dict(r) for r in c.exec_driver_sql("SELECT sequence,action,subject FROM pilot_events WHERE action IN ('DELETE_CASE','REVOKE_PRINCIPAL','REVOKE_TOKEN') ORDER BY sequence").mappings()]
    watermark=c.exec_driver_sql('SELECT coalesce(max(sequence),0) FROM pilot_events').scalar_one()
    migration=c.exec_driver_sql('SELECT version_num FROM alembic_version').scalar_one()
    return seal(dict(pilot_id=state['pilot_id'],epoch=state['epoch'],watermark=watermark,events=events,migration=migration,release_state=release_state(c)))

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
            c.exec_driver_sql("SET LOCAL statement_timeout='10s'")
            c.exec_driver_sql("SET LOCAL lock_timeout='1s'")
            state=c.exec_driver_sql('SELECT pilot_id::text FROM pilot_state WHERE singleton FOR UPDATE').scalar_one()
            if state!=live['pilot_id']:raise ValueError('Restore pilot mismatch')
            if c.exec_driver_sql('SELECT version_num FROM alembic_version').scalar_one()!=MIGRATION:raise ValueError('Restore migration mismatch')
            c.exec_driver_sql("UPDATE pilot_state SET state='PAUSED',epoch=epoch+1,valid_until=clock_timestamp(),reason_code='RESTORE_REVIEW'")
            for event in live['events']:
                if event['action']=='DELETE_CASE':
                    c.execute(text("DELETE FROM analysis_requests WHERE encode(sha256(convert_to(request_id,'UTF8')),'hex')=:id"),{'id':event['subject']})
                elif event['action']=='REVOKE_TOKEN':c.execute(text('DELETE FROM case_verify_tokens WHERE token_sha256=:id'),{'id':event['subject']})
                else:c.execute(text('UPDATE case_principals SET revoked=true WHERE principal_id=CAST(:id AS uuid)'),{'id':event['subject']})
            restored=release_state(c)
            if {k:v for k,v in restored.items() if k!='case_pins'}!={k:v for k,v in live['release_state'].items() if k!='case_pins'}:raise ValueError('Current release or rights mismatch')
            if any(live['release_state']['case_pins'].get(k)!=v for k,v in restored['case_pins'].items()):raise ValueError('Case release pin mismatch')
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
