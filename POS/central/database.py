
# from sqlalchemy import create_engine
# from sqlalchemy.orm import sessionmaker

# from pos.config import DATABASE_URL
# from pos.central.models.txn import Base

# # Create database engine
# engine = create_engine(
#     DATABASE_URL,
#     echo=True
# )

# # Create database session
# SessionLocal = sessionmaker(
#     bind=engine,
#     autoflush=False,
#     autocommit=False
# )


# def get_db():
#     db = SessionLocal()
#     try:
#         yield db
#     finally:
#         db.close()


from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from pos.config import DATABASE_URL
from pos.central.models import (
    Base,
    Txn,
    TxnLine,
    Tender,
    ApprovalLog,
    ReturnLine,
    NoReceiptReturn,
)


engine = create_engine(
    DATABASE_URL,
    echo=True
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()