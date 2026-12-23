"""Authenticated internal governance, without runtime activation."""
from pathlib import Path
from alembic import op
import re
revision='0016_release_admin'
down_revision='0015_llm_attempt_lookup'
branch_labels=None
depends_on=None
def upgrade():op.execute(Path(__file__).with_suffix('.sql').read_text('utf8'))
def downgrade():
    op.execute('DROP FUNCTION eng01_runtime_core_commit(text,text,text,text,integer,jsonb,jsonb,jsonb)')
    op.execute('DROP FUNCTION eng01_runtime_release(text,text),eng01_knowledge_ticket(text)')
    op.execute('DROP FUNCTION eng01_backend_release(text,text,text,text,jsonb)')
    op.execute('DROP FUNCTION eng01_runtime_pin(text,text,jsonb,boolean)')
    op.execute('DROP TABLE backend_case_bindings')
    op.execute('DROP TABLE backend_release_audit,product_releases,backend_actor_grants')
    op.execute('ALTER TABLE knowledge_releases DROP COLUMN backend_state,DROP COLUMN backend_revision,DROP COLUMN backend_digest,DROP COLUMN prepared_principal,DROP COLUMN reviewed_principal,DROP COLUMN rights_until')
    op.execute('DROP FUNCTION eng01_backend_actor(text,text)')
    original=Path(__file__).with_name('0002_db_integrity.sql').read_text('utf8')
    for name in ('eng01_guard_release','eng01_guard_knowledge_content'):
        statement=re.search(r'CREATE FUNCTION '+name+r'\(\).*?END \$\$;',original,re.S).group()
        op.execute(statement.replace('CREATE FUNCTION','CREATE OR REPLACE FUNCTION',1))
