# CORE021 implementation
Approved plan: docs/superpowers/plans/2026-12-17-core-postgres-session.md.
1 Snapshot codec application pure, explicit schema/state/context; tests restore exact continuation for base and scenario. RED then GREEN.
2 Add0013 migration for sessions+receipts and restricted read/CAS functions. Retention purges with existing worker. Prove auth before replay and at commit.
3 Application service loads->computes with no DB lock->CAS commits, transport thin opt-in; settings defaults false, no providers enabled by default.
4 PostgreSQL fixtures and runner only eng01_verify_test_core021_<uuid> created by this run. Do not alter existing DBs/roles. Test restart in separate process, transaction fault, two writers and auth/TTL midflight.
5 Full committed suite, review, docs/backlog status evidence. Existing legacy readiness checks continue recognizing schema0012 when flag off;0013 accepted with new tables required when enabled.
