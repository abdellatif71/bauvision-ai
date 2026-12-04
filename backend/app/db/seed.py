from sqlalchemy.orm import Session

from app.core.security import get_password_hash
from app.db.base import Base
from app.db.session import SessionLocal, engine
from app.models.user import User

DEFAULT_EMAIL = 'admin@bauvision.de'
DEFAULT_PASSWORD = 'admin123'
TEST_EMAIL = 'test@bauvision.de'
TEST_PASSWORD = 'test123'
TEST_FULL_NAME = 'Test Nutzer'


def seed_admin(db_session: Session) -> User:
    user = db_session.query(User).filter(User.email == DEFAULT_EMAIL).one_or_none()
    if user is None:
        user = User(
            email=DEFAULT_EMAIL,
            password_hash=get_password_hash(DEFAULT_PASSWORD),
            full_name='Admin Inspector',
            role='inspector',
        )
        db_session.add(user)
        db_session.commit()
        db_session.refresh(user)
    return user


def seed_test_user(db_session: Session) -> User:
    user = db_session.query(User).filter(User.email == TEST_EMAIL).one_or_none()
    if user is None:
        user = User(
            email=TEST_EMAIL,
            password_hash=get_password_hash(TEST_PASSWORD),
            full_name=TEST_FULL_NAME,
            role='inspector',
        )
        db_session.add(user)
        db_session.commit()
        db_session.refresh(user)
    return user


def seed_default_users(db_session: Session) -> tuple[User, User]:
    return seed_admin(db_session), seed_test_user(db_session)


def create_default_inspector() -> User:
    db = SessionLocal()
    try:
        return seed_admin(db)
    finally:
        db.close()


def create_test_user() -> User:
    db = SessionLocal()
    try:
        return seed_test_user(db)
    finally:
        db.close()


if __name__ == '__main__':
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        admin, test_user = seed_default_users(db)
        print(f'Seeded users: {admin.email}, {test_user.email}')
    finally:
        db.close()
