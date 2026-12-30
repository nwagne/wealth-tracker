from alembic import context
from sqlalchemy import create_engine

from wealth_tracker import models  # noqa: F401
from wealth_tracker.db import Base, url

with create_engine(url).connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
