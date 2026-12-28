from alembic import context

from app.core.config import Settings
from app.database.base import Base
from app.database.session import make_engine
from app.models.audit import AuditLog
from app.models.user import User, UserSession

# Import the mapped classes so all of their tables are present in Base.metadata.
target_metadata = Base.metadata
database_url = Settings().database_url

if context.is_offline_mode():
    context.configure(
        url=database_url, target_metadata=target_metadata,
        literal_binds=True, transactional_ddl=True,
    )
    with context.begin_transaction():
        context.run_migrations()
else:
    engine = make_engine(database_url)
    try:
        with engine.connect() as connection:
            context.configure(
                connection=connection, target_metadata=target_metadata, transactional_ddl=True,
            )
            with context.begin_transaction():
                context.run_migrations()
    finally:
        engine.dispose()
