"""Admin management. There is intentionally no public admin registration endpoint.

  python -m app.cli create-admin --email you@example.com
  python -m app.cli set-password --email you@example.com
"""
import argparse
import getpass
import sys

from sqlalchemy import select

from .core.config import get_settings
from .core.security import hash_password
from .database.session import make_engine, make_session_factory
from .models import AdminUser


def _password() -> str:
    pw = getpass.getpass("Password (min 12 characters): ")
    if len(pw) < 12:
        sys.exit("Password must be at least 12 characters.")
    if pw != getpass.getpass("Repeat password: "):
        sys.exit("Passwords did not match.")
    return pw


def main() -> None:
    p = argparse.ArgumentParser(prog="app.cli")
    p.add_argument("command", choices=["create-admin", "set-password"])
    p.add_argument("--email", required=True)
    a = p.parse_args()
    email = a.email.strip().lower()
    factory = make_session_factory(make_engine(get_settings().database_url))
    with factory() as db:
        user = db.scalar(select(AdminUser).where(AdminUser.email == email))
        if a.command == "create-admin":
            if user:
                sys.exit("An admin with that email already exists. Use set-password.")
            db.add(AdminUser(email=email, password_hash=hash_password(_password())))
            print(f"Admin {email} created.")
        else:
            if not user:
                sys.exit("No admin with that email.")
            user.password_hash = hash_password(_password())
            print("Password updated.")
        db.commit()


if __name__ == "__main__":
    main()
