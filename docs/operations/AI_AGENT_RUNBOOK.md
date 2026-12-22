# Internal rehearsal operations

Only localhost and invocation-owned test databases are eligible. Rules, classifier, dense index and LLM remain off. No external calls, downloads or notifications are authorized. This runbook covers software operation with synthetic data.

## Roles and start

The operator holds a current OPS_ADMIN credential with RELEASE_ADMIN and OPS_READ grants. Case owners and assigned feedback reviewers keep their existing permissions. Create credentials in the isolated database through existing test fixtures. Never put credentials or raw case content in reports.

Starting an opt-in application pauses the shared pilot and advances its epoch. Read status, inspect readiness and the intended release, then explicitly RESUME using the current epoch and a reason code. The lease is at most 30 minutes. RESUME leaves component flags and quotas unchanged. Starting another application pauses the pilot again and requires a fresh review.

## Detection and containment

Use the last closed five-minute window. Below 20 samples report LOW_SAMPLE. No labels means quality NOT_MEASURED. Configured unavailability remains visible in raw HTTP errors. Alert above 5 percent unexpected errors or 500 ms non-model P95. Treat cross-case access, erased data returning, epoch bypass or unauthorized outbound requests as immediate stop conditions.

Record an OPEN incident with a finite reason code. PAUSE with the current epoch and a unique idempotency key. A successful receipt confirms database commit. A network error or UNAVAILABLE does not prove pause succeeded. Re-read status. If the control database cannot confirm state, stop only the pilot-owned listeners and workers using their recorded process handles. Keep existing history and authorized deletion available when the database is reachable.

401 requires a fresh credential. 403 requires checking current grant and role. 409 requires refreshing epoch or incident revision. 422 requires correcting the command. 503 requires checking database availability and logs. Never retry by resetting quotas, extending TTL or enabling a component.

## Recovery and restore

Keep old listeners and workers stopped during cutover. Drain transactions within a bounded timeout. Export the deletion and revocation registry from the current paused authority to a private directory on E. Record its pilot identity, watermark and hash. The hash proves integrity only. A reachable current authority must confirm freshness.

Restore the older backup into a new owned database. Run scripts/reconcile_pilot_restore.py with source and restore URLs supplied through the private environment and the expected current watermark. The command validates the live registry under a source lock, applies deletions and revocations, and leaves the target PAUSED. Missing registry, stale watermark, wrong pilot, wrong migration or inaccessible authority means NO_GO. Validate owner, expiry, replay and history before reviewing RESUME. Preserve global legal KN when deleting a case.

Immutable backup bytes are outside the erasure claim. If both the current database and its latest registry are lost, this procedure cannot establish safe recovery. Keep the service stopped.

## Review, rollback and closure

Transition an incident from OPEN to CONTAINED after containment. Move to RESOLVED only with the expected revision and a digest referring to retained verification evidence. Evidence must support the action taken. Recheck readiness before RESUME. A resolved incident does not activate AI or publish any artifact.

Use the existing release workflow for candidate rollback. Keep quality, rights and independent approval gates. Test schema rollback only on an owned database. Export the pilot journal first. No journal is silently discarded by a migration downgrade.

At session end, PAUSE and verify the receipt. Revoke temporary credentials, stop recorded processes, remove only owned containers and disposable databases, and retain the evidence manifest. Record uncompleted cleanup for the next operator.

## Feedback and improvement

Keep feedback in quarantine until an assigned reviewer confirms it. Preserve the original P1 and provenance. Route approved improvement proposals to B01 data and labels, B02 rules, B03 ML and fusion, B04 encoder and index, B05 retrieval, B06 Agent, B07 LLM and prompts, B08 contracts and runtime, B09 user interface or B10 administration. Every artifact change requires fresh evaluation and approval. No feedback starts training, indexing, prompt edits or publishing automatically.

## Acceptance boundary

A completed synthetic rehearsal establishes internal software operation only. Human usability, real model quality, field drift, external integrations and production activation remain separate acceptance work.

## Reproduce the committed candidate

Use the existing pinned Python environment with Docker Desktop and the cached project image ready. Commit source changes first and choose a new output directory. The runner uses its own checkout imports, exports the commit, strips provider credentials, and creates owned test databases.

```powershell
.venv/Scripts/python.exe scripts/check_b12.py --output reports/local/b12-rehearsal-001
```

The opt-in server setting is ENG01_INTERNAL_PILOT_ENABLED. Its default is false. It requires backend admin operations and migration0019. The runner enables it only in its isolated profile. Keep real environment files and databases unchanged when reproducing this rehearsal.

Runtime engine factories use NullPool to release connections at transaction end. This avoids accumulating idle pools across short-lived applications and stores. The non-model latency gate is rerun with this behavior. A future connection reuse change must preserve lifecycle cleanup and pass the same performance and concurrency checks.
