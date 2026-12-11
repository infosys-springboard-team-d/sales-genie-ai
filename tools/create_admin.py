from __future__ import annotations

import getpass
import os

from dotenv import load_dotenv
from sqlalchemy.orm import Session

from api.auth import create_initial_admin
from db.database import create_database_engine


def main() -> None:
    load_dotenv()
    email = input("Administrator email: ").strip()
    password = getpass.getpass("Administrator password (12+ characters): ")
    confirmation = getpass.getpass("Confirm administrator password: ")
    if password != confirmation:
        raise SystemExit("Passwords do not match.")

    engine = create_database_engine(
        os.environ.get("DATABASE_URL", "sqlite:///./salesgenie.db")
    )
    try:
        with Session(engine) as session, session.begin():
            try:
                create_initial_admin(session, email, password)
            except ValueError as error:
                raise SystemExit(str(error)) from error
        print(f"Administrator account created for {email.strip().lower()}.")
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
