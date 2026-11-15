"""HR admin command: `python -m jobsboard.users {add,set-password,move-office} ...`.

Passwords are typed at a prompt (not echoed), never passed on the command line."""
from __future__ import annotations

import argparse
import getpass
import sys

from jobsboard.auth.admin import AdminError, add_user, move_office, set_password
from jobsboard.auth.models import Role
from jobsboard.auth.passwords import WeakPassword
from jobsboard.db.engine import transaction


def _ask_password() -> str:
    first = getpass.getpass("New password: ")
    if first != getpass.getpass("Repeat password: "):
        raise AdminError("the passwords do not match")
    return first


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m jobsboard.users")
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="create an account")
    add.add_argument("--email", required=True)
    add.add_argument("--name", required=True)
    add.add_argument("--role", required=True, choices=[r.value for r in Role])
    add.add_argument("--office", required=True, help="office id, e.g. us-nyc")
    add.add_argument("--manager-email")

    pw = sub.add_parser("set-password", help="change a password")
    pw.add_argument("--email", required=True)

    mv = sub.add_parser("move-office", help="move an employee to another office")
    mv.add_argument("--email", required=True)
    mv.add_argument("--office", required=True)

    args = parser.parse_args(argv)
    try:
        if args.command == "add":
            password = _ask_password()
            with transaction() as s:
                add_user(s, args.email, args.name, Role(args.role), args.office, password,
                         args.manager_email)
        elif args.command == "set-password":
            password = _ask_password()
            with transaction() as s:
                set_password(s, args.email, password)
        else:
            with transaction() as s:
                move_office(s, args.email, args.office)
    except (AdminError, WeakPassword) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print("done")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
