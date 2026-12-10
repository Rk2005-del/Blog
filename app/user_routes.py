from fastapi import APIRouter,Depends,status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.api.deps import get_db
from app.schemas.user import Usercreate,UserOut,ResponseToken
from app.models.user import User
from app.core.security import create_access_token,verify_password,hash_password
from app.core.logger import Logger
from app.core.exceptions import ConflictException,ValidationException,AuthenticationException
from app.core.validator import PasswordValidator,EmailValidator


router=APIRouter(tags=["Authentication"])
@router.post("/register",response_model=UserOut,status_code=status.HTTP_201_CREATED)
def register(user_in:Usercreate,db:Session=Depends(get_db)):
    # validate email and password
    EmailValidator.validate(user_in.email)
    PasswordValidator.validate(user_in.password)
    Logger.info(f"Attempting to register user:{user_in.email}")
    existing=db.query(User).filter(User.email==user_in.email).first()
    if existing:
        Logger.warning(f"registration email already existed: {user_in.email}")
        raise ConflictException("Email already existed")

    try:
        user=User(
            email=user_in.email,
            password=hash_password(user_in.password),
            username=user_in.email.split('@')[0]  # Generate username from email

        )
        db.add(user)
        db.commit()
        db.refresh(user)
        Logger.info(f"user registered successfully {user_in.email}")
        return user

    except IntegrityError as e:
        db.rollback()
        Logger.warning(f"Database error during registration :{ str(e)}")
        raise ValidationException("Failed to register User")


@router.post("/login",response_model=ResponseToken)
def login(user_in:Usercreate,db:Session=Depends(get_db)):

    Logger.info(f"Attempting to log in user: {user_in.email}")
    user=db.query(User).filter(User.email==user_in.email).first()
    if not user:
        Logger.warning(f"Login Failed User not found:{user_in.email}")
        raise AuthenticationException("Invalid email or password")
    if not verify_password(user_in.password,user.password):
        Logger.warning(f"Login Failed Incorrect password  found:{user_in.email}")
        raise AuthenticationException("Invalid email or password")
    access_token=create_access_token(data={"user_id":user.id,"sub":user.email})
    Logger.info(f"User login in successfully:{user_in.email}")
    return ResponseToken(access_token=access_token,token_type="bearer",user_id=user.id,role=user.role,email=user.email)



