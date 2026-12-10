import re
# from pybloom_live import BloomFilter
from app.core.exceptions import ValidationException

class PasswordValidator:
    @staticmethod
    def validate(password:str)->None:
        if len(password)<8:
            raise ValidationException("Password must be at least 8 characters")
        if not re.search(r'[A-Z]',password):
            raise ValidationException("Password must contain at least one uppercase letter")
        if not re.search(r'[a-z]',password):
            raise ValidationException("Password must contain at least one lowercase letter")
        if not re.search(r'[0-9]',password):
            raise ValidationException("Password must contain at least one number")

class EmailValidator:
    @staticmethod
    def validate(email:str)->None:
        pattern=r'^[a-zA-z0-9./%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern,email):
            raise ValidationException("Invalid Email format")

class StringValidator:
    @staticmethod
    def validate_length(value:str,field_name:str,min_len:int=1,max_len:int=255)->None:
        if not value or value.strip()=="":
            raise ValidationException(f"{field_name} cannot be empty")

# class UniqueUser:
#     # create bloom filter only once
#     bloom = BloomFilter(
#          capacity=1000000,
#          error_rate=0.01
#          )
#     @staticmethod
#     def check_user(user_id:str):
#         if user_id in UniqueUser.bloom:
#          return "User might already exist"

#         UniqueUser.bloom.add(user_id)
#         return "New user"