
from sqlalchemy import select

from db.session import get_session
from db.models import Business


def list_business() -> list[Business]:
    with get_session() as session:
        return list(session.scalars(select(Business).order_by(Business.name)))