import logging
from logging.config import fileConfig

from alembic import context
from flask import current_app

# alembic reads this file first, so we point it at our flask app db
config = context.config
fileConfig(config.config_file_name)
logger = logging.getLogger("alembic.env")

db = current_app.extensions["migrate"].db

# use the same database url that the app uses (.env -> Config)
try:
    db_url = db.engine.url.render_as_string(hide_password=False)
except AttributeError:
    db_url = str(db.engine.url)
config.set_main_option("sqlalchemy.url", db_url.replace("%", "%%"))


def get_metadata():
    # the models in pos/central/models.py are the schema we compare against
    return db.metadata


def run_migrations_offline():
    # only prints the sql, does not connect to mysql
    context.configure(
        url=config.get_main_option("sqlalchemy.url"),
        target_metadata=get_metadata(),
        literal_binds=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    def skip_empty(context, revision, directives):
        # dont create an empty migration file when nothing changed
        if getattr(config.cmd_opts, "autogenerate", False) and directives[0].upgrade_ops.is_empty():
            directives[:] = []

    # normal mode: connect to the db and run upgrade() / downgrade()
    with db.engine.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=get_metadata(),
            process_revision_directives=skip_empty,
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
