from __future__ import annotations

import os
import secrets

from argon2 import PasswordHasher
from sqlalchemy import select
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

from db.database import create_database_engine
from db.models import Lead, User


LOAD_TEST_DATABASE = "salesgenie_loadtest"
LOAD_TEST_USER_EMAIL = "locust-user@example.test"
LEAD_COUNT = 100


def main() -> None:
    database_url = os.environ.get("DATABASE_URL", "")
    parsed_url = make_url(database_url) if database_url else None
    if (
        parsed_url is None
        or parsed_url.get_backend_name() != "postgresql"
        or parsed_url.host != "postgres"
        or parsed_url.database != LOAD_TEST_DATABASE
    ):
        raise SystemExit(
            "Refusing to seed load-test data unless DATABASE_URL targets "
            f"{LOAD_TEST_DATABASE!r} on the Compose postgres service."
        )

    engine = create_database_engine(database_url)
    password = secrets.token_urlsafe(32)
    try:
        with Session(engine) as session, session.begin():
            user = session.scalar(
                select(User).where(User.email == LOAD_TEST_USER_EMAIL)
            )
            if user is None:
                user = User(email=LOAD_TEST_USER_EMAIL)
                session.add(user)
            user.password_hash = PasswordHasher().hash(password)
            user.role = "member"
            user.status = "approved"

            existing_emails = set(
                session.scalars(
                    select(Lead.email).where(
                        Lead.email.like("locust-lead-%@example.test")
                    )
                ).all()
            )
            for index in range(1, LEAD_COUNT + 1):
                email = f"locust-lead-{index:03d}@example.test"
                if email in existing_emails:
                    continue
                session.add(
                    Lead(
                        company_name=f"Load Test Prospect {index:03d}",
                        industry="Synthetic QA",
                        contact_name=f"Load Test Contact {index:03d}",
                        email=email,
                        lead_status="New",
                        estimated_value=10000.0 + index,
                    )
                )
    finally:
        engine.dispose()

    print(f"{LOAD_TEST_USER_EMAIL}|{password}")


if __name__ == "__main__":
    main()
