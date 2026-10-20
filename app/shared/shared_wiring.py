from app.shared.database import SessionDep, SQLAlchemyUnitOfWork
from app.shared.unit_of_work import UnitOfWork


def provide_unit_of_work(session: SessionDep) -> UnitOfWork:
    return SQLAlchemyUnitOfWork(session)
