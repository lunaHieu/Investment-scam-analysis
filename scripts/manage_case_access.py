"""Trusted operator enrollment using the existing migration database settings."""
import argparse
from hashlib import sha256
from secrets import token_urlsafe
from uuid import UUID, uuid4

from sqlalchemy import text

from eng01.infrastructure.config import settings_for
from eng01.infrastructure.postgres import make_engine


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    create = sub.add_parser("create-principal")
    create.add_argument("role", choices=("OWNER", "OPS_ADMIN", "CASE_REVIEWER"))
    create.add_argument("--hours", type=int, choices=range(1, 25), default=8, metavar="1..24")
    bind = sub.add_parser("bind-case")
    bind.add_argument("request_id")
    bind.add_argument("principal_id", type=UUID)
    review = sub.add_parser("assign-reviewer")
    review.add_argument("request_id")
    review.add_argument("principal_id", type=UUID)
    revoke = sub.add_parser("revoke-principal")
    revoke.add_argument("principal_id", type=UUID)
    args = parser.parse_args()

    engine = make_engine(settings_for("migration"))
    try:
        if args.command == "create-principal":
            principal = uuid4()
            credential = token_urlsafe(32)
            with engine.begin() as c:
                c.execute(text("""
                    INSERT INTO case_principals(principal_id, role, credential_sha256, expires_at)
                    VALUES (:id, :role, :digest, clock_timestamp() + make_interval(hours => :hours))
                """), dict(id=principal, role=args.role, digest=sha256(credential.encode("ascii")).hexdigest(),
                           hours=args.hours))
            print(f"Principal ID {principal}")
            print(f"Credential {credential}")
            return
        with engine.begin() as c:
            if args.command == "bind-case":
                outcome = c.execute(text("""
                    INSERT INTO case_owners(request_id, principal_id)
                    SELECT r.request_id, p.principal_id FROM analysis_requests r CROSS JOIN case_principals p
                    WHERE r.request_id = :request AND r.caller_mode = 'kltn_workbench'
                      AND r.expires_at > clock_timestamp() AND p.principal_id = :id
                      AND p.role = 'OWNER' AND NOT p.revoked AND p.expires_at > clock_timestamp()
                    ON CONFLICT (request_id) DO NOTHING
                """), dict(request=args.request_id, id=args.principal_id))
            elif args.command == "assign-reviewer":
                outcome = c.execute(text("""
                    INSERT INTO case_reviewers(request_id,principal_id)
                    SELECT r.request_id,p.principal_id FROM analysis_requests r CROSS JOIN case_principals p
                    WHERE r.request_id=:request AND r.expires_at>clock_timestamp()
                      AND p.principal_id=:id AND p.role='CASE_REVIEWER'
                      AND NOT p.revoked AND p.expires_at>clock_timestamp()
                    ON CONFLICT DO NOTHING
                """), dict(request=args.request_id, id=args.principal_id))
            else:
                outcome = c.execute(text("UPDATE case_principals SET revoked=TRUE WHERE principal_id=:id"),
                                    {"id": args.principal_id})
            if outcome.rowcount != 1:
                raise SystemExit("Case or principal unavailable, or case already assigned.")
            print("Operation completed.")
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
