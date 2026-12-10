from sqlalchemy import Column,INTEGER,DateTime,String
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database.base import Base

class User(Base):
    __tablename__="users"
    id=Column(INTEGER,primary_key=True,index=True)
    username=Column(String,unique=True,index=True,nullable=False)
    email=Column(String(255),unique=True,index=True,nullable=False)
    password=Column(String(255),nullable=False)
    role=Column(String(50),default="user")
    created_at=Column(DateTime,default=datetime.utcnow)
    updated_at=Column(DateTime,default=datetime.utcnow,onupdate=datetime.utcnow)
    # Relationships
    # user delete hona par cascade all blog delete kar dega us user ka
    blogs=relationship("Blog",back_populates="author",cascade="all,delete-orphan")

    def __repr__(self)->str:
        return f"<User(id={self.id},email='{self.email},role='{self.role})>"

