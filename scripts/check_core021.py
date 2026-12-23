"""Run verification in an ephemeral PostgreSQL container, never the user's database."""
import argparse
import json
import os
from pathlib import Path
import re
import secrets
import subprocess
import sys
import time
from uuid import uuid4

from alembic import command
from alembic.config import Config
from psycopg import sql
from sqlalchemy import create_engine, text, URL
from sqlalchemy.exc import SQLAlchemyError

DOCKER = ["docker", "--host", "npipe:////./pipe/dockerDesktopLinuxEngine"]


def docker(*args):
    return subprocess.check_output([*DOCKER, *args], text=True, encoding="utf8", stderr=subprocess.PIPE).strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--log-dir", type=Path, default=Path("reports/local/core021"))
    parser.add_argument("pytest_args", nargs="*", default=["tests/test_core_021_postgres.py", "-q"])
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    output = args.log_dir.resolve()
    output.mkdir(parents=True, exist_ok=True)
    name = "eng01-core021-" + uuid4().hex
    database = "eng01_verify_test_core021_" + uuid4().hex
    assert re.fullmatch(r"eng01-core021-[a-f0-9]{32}", name)
    assert re.fullmatch(r"eng01_verify_test_core021_[a-f0-9]{32}", database)
    created = False
    engines = []
    password = secrets.token_hex(24)
    try:
        # Reuse an already installed project image. Never pull or touch its container.
        image = docker("inspect", "--format", "{{.Config.Image}}", "eng01-local-postgres-1")
        env = {**os.environ, "POSTGRES_PASSWORD": password}
        subprocess.run([*DOCKER, "run", "--detach", "--rm", "--pull=never",
            "--name", name, "--label", "eng01.test-owner=" + name,
            "--publish", "127.0.0.1::5432", "--env", "POSTGRES_USER=eng01",
            "--env", "POSTGRES_DB=postgres", "--env", "POSTGRES_PASSWORD", image],
            env=env, capture_output=True, check=True)
        created = True
        port = int(docker("port", name, "5432/tcp").split(":")[-1])
        for _ in range(100):
            ready = subprocess.run([*DOCKER, "exec", name, "pg_isready", "-h", "127.0.0.1", "-U", "eng01"],
                                   capture_output=True).returncode == 0
            if ready:
                break
            time.sleep(.2)
        else:
            raise RuntimeError("Isolated PostgreSQL did not become ready")
        def url(role, db=database):
            return URL.create("postgresql+psycopg", username=role, password=password,
                              host="127.0.0.1", port=port, database=db)
        admin = create_engine(url("eng01", "postgres"), hide_parameters=True)
        engines.append(admin)
        with admin.connect().execution_options(isolation_level="AUTOCOMMIT") as c:
            raw = c.connection.driver_connection
            for role in ("eng01_migrator", "eng01_app", "eng01_maintenance", "eng01_reviewer"):
                c.exec_driver_sql(sql.SQL("CREATE ROLE {} LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS PASSWORD {}")
                    .format(sql.Identifier(role), sql.Literal(password)).as_string(raw))
            c.exec_driver_sql(sql.SQL("CREATE DATABASE {} OWNER eng01_migrator").format(sql.Identifier(database)).as_string(raw))
        setup = create_engine(url("eng01"), hide_parameters=True)
        engines.append(setup)
        with setup.begin() as c:
            c.exec_driver_sql("CREATE EXTENSION vector")
            c.exec_driver_sql("REVOKE CREATE ON SCHEMA public FROM PUBLIC")
            c.exec_driver_sql("ALTER SCHEMA public OWNER TO eng01_migrator")
            c.exec_driver_sql("GRANT USAGE ON SCHEMA public TO eng01_app,eng01_maintenance,eng01_reviewer")
        migration = create_engine(url("eng01_migrator"), hide_parameters=True)
        engines.append(migration)
        cfg = Config(str(root / "alembic.ini"))
        cfg.set_main_option("script_location", str(root / "migrations"))
        with migration.begin() as c:
            cfg.attributes["connection"] = c
            command.upgrade(cfg, "head")
        with setup.connect() as c:
            info = {"container": name, "database": database, "server_version": c.exec_driver_sql("SHOW server_version").scalar_one(),
                    "pgvector": c.exec_driver_sql("SELECT extversion FROM pg_extension WHERE extname='vector'").scalar_one(),
                    "migration": c.exec_driver_sql("SELECT version_num FROM alembic_version").scalar_one()}
        (output / "database.json").write_text(json.dumps(info, indent=2) + "\n", encoding="utf8")
        print(json.dumps(info), flush=True)
        child_env = {**os.environ, "PYTHONPATH": str(root / "src"), "PYTHONUTF8": "1",
            "ENG01_TEST_CONTAINER":name,
            "ENG01_TEST_DATABASE": "1", "ENG01_VERIFY_TEST_ADMIN_URL": url("eng01").render_as_string(hide_password=False),
            "ENG01_CORE_TEST_RUNTIME_URL": url("eng01_app").render_as_string(hide_password=False),
            "ENG01_VERIFY_TEST_REVIEWER_URL": url("eng01_reviewer").render_as_string(hide_password=False),
            "ENG01_DB_HOST": "127.0.0.1", "ENG01_DB_PORT": str(port), "ENG01_DB_NAME": database,
            "ENG01_DB_USER": "eng01_app", "ENG01_DB_PASSWORD": password, "ENG01_PROJECT_ROOT": str(root)}
        test_args = args.pytest_args or ["tests/test_core_021_postgres.py", "-q"]
        with (output / "pytest.txt").open("w", encoding="utf8") as log:
            result = subprocess.run([sys.executable, "-B", "-m", "pytest", *test_args],
                                    cwd=root, env=child_env, stdout=log, stderr=subprocess.STDOUT)
        print("\n".join((output / "pytest.txt").read_text(encoding="utf8").splitlines()[-16:]), flush=True)
        return result.returncode
    except (OSError, ValueError, RuntimeError, SQLAlchemyError, subprocess.SubprocessError):
        print("CORE021 verification setup failed; credentials redacted.", file=sys.stderr)
        return 2
    finally:
        for engine in engines:
            engine.dispose()
        if created:
            # Exact randomly named container owned by this invocation only.
            owner = docker("inspect", "--format", '{{index .Config.Labels "eng01.test-owner"}}', name)
            if owner != name:
                raise RuntimeError("Refusing cleanup of a container not created by this run")
            subprocess.run([*DOCKER, "stop", name], capture_output=True, check=True)


if __name__ == "__main__":
    raise SystemExit(main())
