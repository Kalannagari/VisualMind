from alembic import context

from app.config import Settings
from app.models import Base
from app.db import open_engine

settings = Settings()
if context.is_offline_mode():
    context.configure(url=settings.database_url.get_secret_value(), literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()
else:
    engine = open_engine(settings)
    try:
        with engine.connect() as connection:
            context.configure(connection=connection, target_metadata=Base.metadata)
            with context.begin_transaction():
                context.run_migrations()
    finally:
        engine.dispose()
