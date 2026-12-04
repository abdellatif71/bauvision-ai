from sqlalchemy.orm import Session

from app.core.security import get_password_hash
from app.db.base import Base
from app.db.session import SessionLocal, engine
from app.models.user import User

DEFAULT_EMAIL = 'admin@bauvision.de'
DEFAULT_PASSWORD = 'admin123'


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


def create_default_inspector() -> User:
    db = SessionLocal()
    try:
        return seed_admin(db)
    finally:
        db.close()


if __name__ == '__main__':
    Base.metadata.create_all(bind=engine)
    user = create_default_inspector()
    print(f'Created default inspector: {user.email}')
