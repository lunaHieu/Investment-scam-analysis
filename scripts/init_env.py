"""Separate local credential files; preserve passwords during the bootstrap upgrade."""
import json
import secrets
from pathlib import Path
from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[1]


def write_env(path, values):
    path.write_text("\n".join(f"{k}={v}" for k, v in values.items() if v is not None) + "\n", encoding="utf-8")


def main():
    target, admin = ROOT / ".env", ROOT / ".env.db-admin"
    existing = dict(dotenv_values(target, encoding="utf-8-sig")) if target.exists() else {}
    base = dict(dotenv_values(ROOT / ".env.example"))
    if not admin.exists():
        if existing and existing.get("ENG01_DB_USER") != "eng01":
            raise SystemExit("Administrator env is missing; restore .env.db-admin before continuing.")
        admin_values = existing or base.copy()
        admin_values["ENG01_DB_USER"] = "eng01"
        if admin_values.get("ENG01_DB_PASSWORD") in {None, "CHANGE_ME_USE_SETUP"}:
            admin_values["ENG01_DB_PASSWORD"] = secrets.token_hex(24)
        lock = ROOT / "infrastructure/images.lock.json"
        if lock.exists():
            admin_values["ENG01_POSTGRES_IMAGE"] = json.loads(lock.read_text(encoding="utf-8"))["postgres_image"]
        write_env(admin, admin_values)
    common = dict(dotenv_values(admin, encoding="utf-8-sig"))
    for filename, user in [(".env", "eng01_app"), (".env.migration", "eng01_migrator"),
                           (".env.maintenance", "eng01_maintenance"), (".env.review", "eng01_reviewer")]:
        path = ROOT / filename
        if path.exists():
            current = dict(dotenv_values(path, encoding="utf-8-sig"))
            if current.get("ENG01_DB_USER") == user:
                continue
            if filename != ".env" or current.get("ENG01_DB_USER") != "eng01":
                raise SystemExit("Unexpected credential owner; files were preserved for review.")
        values = common.copy()
        values["ENG01_DB_USER"] = user
        values["ENG01_DB_PASSWORD"] = secrets.token_hex(24)
        write_env(path, values)
    print("Separate runtime/migration/maintenance/review/admin env files ready; no secrets printed.")


if __name__ == "__main__":
    main()
