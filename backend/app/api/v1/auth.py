from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.security import create_access_token, decode_access_token, get_password_hash, verify_password
from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserPublic

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl='/api/v1/auth/login', auto_error=True)


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    payload = decode_access_token(token)
    if payload is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Token ungültig oder abgelaufen')

    user_id = payload.get('sub')
    if not user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Token ohne Benutzerkennung')

    try:
        parsed_user_id = UUID(str(user_id))
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Token ungültig') from exc

    user = db.query(User).filter(User.id == parsed_user_id).one_or_none()
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Benutzer nicht gefunden')

    return user


@router.post('/login', response_model=TokenResponse)
def login(body: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    email = body.email.lower()
    user = db.query(User).filter(User.email == email).one_or_none()

    if user is None:
        # Support the default seed user without requiring an explicit migration step.
        if email == 'admin@bauvision.de':
            user = User(
                email=email,
                password_hash=get_password_hash('admin123'),
                full_name='Admin Inspector',
                role='inspector',
            )
            db.add(user)
            db.commit()
            db.refresh(user)
        else:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Falsche E-Mail oder Passwort')

    if not verify_password(body.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Falsche E-Mail oder Passwort')

    token = create_access_token(str(user.id), {'email': user.email})
    return TokenResponse(access_token=token, token_type='bearer')


@router.get('/me', response_model=UserPublic)
def get_me(current_user: User = Depends(get_current_user)) -> User:
    return current_user


@router.post('/register', response_model=UserPublic, status_code=status.HTTP_201_CREATED)
def register(body: RegisterRequest, db: Session = Depends(get_db)) -> User:
    email = body.email.lower()
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='E-Mail bereits registriert')

    user = User(
        email=email,
        password_hash=get_password_hash(body.password),
        full_name=body.full_name,
        role='inspector',
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
