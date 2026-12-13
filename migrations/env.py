from alembic import context

from eng01.infrastructure.postgres import make_engine
from eng01.infrastructure.config import settings_for


if context.is_offline_mode():
    context.configure(url="postgresql+psycopg://", literal_binds=True, dialect_opts={"paramstyle": "named"})
    with context.begin_transaction():
        context.run_migrations()
elif context.config.attributes.get('connection') is not None:
    context.configure(connection=context.config.attributes['connection'])
    with context.begin_transaction():
        context.run_migrations()
else:
    engine = make_engine(settings_for("migration"))
    try:
        with engine.connect() as connection:
            context.configure(connection=connection)
            with context.begin_transaction():
                context.run_migrations()
    finally:
        engine.dispose()
