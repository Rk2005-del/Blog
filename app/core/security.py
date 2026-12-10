from passlib.context import CryptContext
from passlib.exc import UnknownHashError
from jose import jwt,JWTError
from datetime import datetime,timedelta
from fastapi.security import OAuth2PasswordBearer
from app.core.config import settings
from app.core.exceptions import AuthenticationException

pwd_context = CryptContext(
    schemes=["argon2"],
    deprecated="auto"
)
oauth2_scheme=OAuth2PasswordBearer(tokenUrl="login")

# Hash password
def hash_password(password: str)-> str:
    return pwd_context.hash(password)

# Verify password
def verify_password(plain_password:str, hashed_password:str)->bool:
    try:
      return pwd_context.verify( plain_password,hashed_password)
    except UnknownHashError:
       return False

def create_access_token(data:dict,expires_delta:timedelta=None)->str:
   to_encode=data.copy()
   expire=datetime.utcnow()+(expires_delta or timedelta(minutes=15))
   to_encode.update({"exp":expire})
   encoded_jwt=jwt.encode(to_encode,settings.SECRET_KEY,algorithm=settings.ALGORITHM)
   return encoded_jwt

# decode karnta samay multiple algorithm ho saktei hai isliya list hai
def decode_access_token(token:str)->dict:
   try:
      payload=jwt.decode(token,settings.SECRET_KEY,algorithms=[settings.ALGORITHM])
      return payload
   except JWTError:
      raise AuthenticationException("Invalid Token")
   