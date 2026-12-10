from fastapi import Depends
from sqlalchemy.orm import Session
from jose import JWTError,jwt
from app.core.config import settings
from app.core.security import oauth2_scheme
from app.database.session import SessionLocal
from app.models.user import User
from app.core.exceptions import AuthenticationException
from app.core.logger import Logger

def get_db():
    db=SessionLocal()
    try:
        yield db

    finally:
        db.close()

def get_current_user(token:str=Depends(oauth2_scheme),db:Session=Depends(get_db))->User:
    try:
        payload=jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]


        )
        user_id:int=payload.get("user_id")
        if user_id is None:
            raise AuthenticationException("Invalid Token: Missing  User id")
    
    except JWTError as e:
        Logger.error(f"Jwt token decoding {e}")
        raise AuthenticationException("Invalid token")
    user=db.query(User).filter(User.id==user_id).first()
    if user is None:
        raise AuthenticationException("User not found")
    Logger.info(f"Authenticated  user :{user.email}(ID:{user.id})")
    return user



