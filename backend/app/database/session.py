from sqlalchemy import Engine, create_engine, event


def make_engine(database_url: str) -> Engine:
    engine = create_engine(database_url, hide_parameters=True, connect_args={"timeout": 10})

    @event.listens_for(engine, "connect")
    def configure_connection(connection, _):
        # Let SQLAlchemy begin transactions explicitly, including for DDL.
        connection.isolation_level = None
        connection.execute("PRAGMA foreign_keys = ON")

    @event.listens_for(engine, "begin")
    def begin(connection):
        if connection.get_execution_options().get("sqlite_immediate"):
            connection.exec_driver_sql("BEGIN IMMEDIATE")
        else:
            connection.exec_driver_sql("BEGIN")

    return engine
