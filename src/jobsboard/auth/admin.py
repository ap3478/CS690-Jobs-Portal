"""HR account administration, shared by the seed command and `python -m jobsboard.users`.

There is no public sign-up (Phase 0 step 5): accounts, roles, offices and manager links
come from here, as an internal company's HR data would provide them (A-8)."""
from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from jobsboard.auth.models import OfficeRow, Role, UserRow
from jobsboard.auth.passwords import hash_password
from jobsboard.auth.service import normalize_email


class AdminError(ValueError):
    """A request HR cannot carry out (unknown office or user, duplicate email)."""


def get_user_by_email(s: Session, email: str) -> UserRow | None:
    return s.execute(
        select(UserRow).where(UserRow.email == normalize_email(email))
    ).scalar_one_or_none()


def _office(s: Session, office_id: str) -> OfficeRow:
    office = s.get(OfficeRow, office_id)
    if office is None:
        raise AdminError(f"unknown office: {office_id}")
    return office


def _manager_id(s: Session, manager_email: str | None) -> str | None:
    if manager_email is None:
        return None
    manager = get_user_by_email(s, manager_email)
    if manager is None:
        raise AdminError(f"unknown manager: {manager_email}")
    return manager.id


def upsert_office(
    s: Session,
    office_id: str,
    name: str,
    country: str | None,
    legal_entity: str,
    transfer_basis: str | None = None,
) -> bool:
    """Create or update an office. Returns True if it was created. `transfer_basis` is how data
    reaches the US headquarters (A-16, shown in the privacy notice, S-17 R4)."""
    office = s.get(OfficeRow, office_id)
    if office is None:
        s.add(OfficeRow(id=office_id, name=name, country=country, legal_entity=legal_entity,
                        transfer_basis=transfer_basis))
        s.flush()
        return True
    office.name, office.country, office.legal_entity = name, country, legal_entity
    office.transfer_basis = transfer_basis
    return False


def add_user(
    s: Session,
    email: str,
    display_name: str,
    role: Role,
    office_id: str,
    password: str,
    manager_email: str | None = None,
) -> UserRow:
    if get_user_by_email(s, email) is not None:
        raise AdminError(f"a user with email {normalize_email(email)} already exists")
    _office(s, office_id)
    user = UserRow(
        id=uuid.uuid4().hex,
        email=normalize_email(email),
        password_hash=hash_password(password),
        display_name=display_name,
        role=role.value,
        office_id=office_id,
        manager_id=_manager_id(s, manager_email),
    )
    s.add(user)
    s.flush()
    return user


def update_user(
    s: Session,
    email: str,
    display_name: str,
    role: Role,
    office_id: str,
    manager_email: str | None = None,
) -> bool:
    """Bring an existing user's details in line. Never changes the password. Returns True
    if anything changed."""
    user = get_user_by_email(s, email)
    if user is None:
        raise AdminError(f"unknown user: {email}")
    _office(s, office_id)
    wanted = (display_name, role.value, office_id, _manager_id(s, manager_email))
    current = (user.display_name, user.role, user.office_id, user.manager_id)
    if wanted == current:
        return False
    user.display_name, user.role, user.office_id, user.manager_id = wanted
    return True


def set_password(s: Session, email: str, password: str) -> None:
    user = get_user_by_email(s, email)
    if user is None:
        raise AdminError(f"unknown user: {email}")
    user.password_hash = hash_password(password)


def move_office(s: Session, email: str, office_id: str) -> None:
    """HR moves an employee (AC-29). Existing applications keep the jurisdiction frozen when
    they were made; that is S-17's rule and is not touched here."""
    user = get_user_by_email(s, email)
    if user is None:
        raise AdminError(f"unknown user: {email}")
    _office(s, office_id)
    user.office_id = office_id
