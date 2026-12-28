import argparse
from getpass import GetPassWarning, getpass
import warnings

from pydantic import ValidationError
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import Settings
from app.database.session import make_engine
from app.schemas.users import CreateUser
from app.services.auth_bootstrap import AdministratorExistsError, create_admin


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m app.cli")
    commands = parser.add_subparsers(dest="command", required=True)
    bootstrap = commands.add_parser("create-admin", help="Create the initial administrator")
    bootstrap.add_argument("--username", required=True)
    args = parser.parse_args()

    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", GetPassWarning)
            password = getpass("Password: ")
            confirmation = getpass("Confirm password: ")
    except (GetPassWarning, EOFError, KeyboardInterrupt, OSError):
        bootstrap.exit(1, "An interactive password prompt is required.\n")
    if password != confirmation:
        bootstrap.exit(1, "Passwords did not match.\n")

    try:
        credentials = CreateUser(username=args.username, password=password)
        engine = make_engine(Settings().database_url)
    except ValidationError:
        bootstrap.exit(1, "Invalid bootstrap input or configuration.\n")

    try:
        create_admin(engine, credentials)
    except AdministratorExistsError:
        bootstrap.exit(1, "An administrator already exists.\n")
    except SQLAlchemyError:
        bootstrap.exit(1, "Could not create administrator. Check the database and migration.\n")
    finally:
        engine.dispose()
    print("Administrator created.")


if __name__ == "__main__":
    main()
