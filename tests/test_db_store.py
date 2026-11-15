"""PostgreSQL store for S-1 (plan v2 Phase 0, step 2).

Infrastructure test, not an AC test: an application and its stage survive a fresh
connection to the database, which stands in for a server restart. The full restart test
with a separate server process is AC-12 (S-6).
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from jobsboard.auth.admin import get_user_by_email
from jobsboard.db.stores import SqlApplicationStore
from jobsboard.pipeline import Stage, move_stage
from jobsboard.settings import get_settings


def test_application_and_stage_survive_a_fresh_connection(new_application):
    url = get_settings().database_url
    posting_id, a_id = new_application("applicant.us@example.com")  # real ids since S-7

    first = create_engine(url)
    with Session(first) as session, session.begin():
        store = SqlApplicationStore(session)
        a = store.get(a_id)
        b = store.create(posting_id, get_user_by_email(session, "applicant.uk@example.com").id)
        move_stage(store, a.application_id, Stage.SCREENED)
    first.dispose()  # drop every pooled connection, as a restart would

    second = create_engine(url)
    with Session(second) as session:
        apps = SqlApplicationStore(session).list_for_posting(posting_id)
    second.dispose()

    assert [x.application_id for x in apps] == [a.application_id, b.application_id]
    assert [x.stage for x in apps] == [Stage.SCREENED, Stage.APPLIED]
