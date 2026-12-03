from app.core.security import get_password_hash
from app.db.base import Base
from app.db.session import SessionLocal, engine
from app.models.user import User

DEFAULT_EMAIL = 'admin@bauvision.de'
DEFAULT_PASSWORD = 'admin123'


def create_default_inspector() -> User:
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == DEFAULT_EMAIL).one_or_none()
        if user is None:
            user = User(
                email=DEFAULT_EMAIL,
                password_hash=get_password_hash(DEFAULT_PASSWORD),
                full_name='Admin Inspector',
                role='inspector',
            )
            db.add(user)
            db.commit()
            db.refresh(user)
        return user
    finally:
        db.close()


if __name__ == '__main__':
    Base.metadata.create_all(bind=engine)
    user = create_default_inspector()
    print(f'Created default inspector: {user.email}')
