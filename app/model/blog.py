from sqlalchemy import Column,INTEGER,DateTime,String,ForeignKey,Text
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.database.base import Base

class Blog(Base):
    __tablename__="blogs"
    id=Column(INTEGER,primary_key=True,index=True)
    title=Column(String,nullable=False,index=True)
    author_id=Column(INTEGER,ForeignKey('users.id'))
    # unique field for content consume url mei title show hota hai
    slug=Column(String,unique=True,index=True)
    content=Column(Text)
    created_at=Column(DateTime,default=lambda: datetime.now(timezone.utc))
    updated_at=Column(DateTime,default=lambda: datetime.now(timezone.utc),onupdate=lambda: datetime.now(timezone.utc))

    author=relationship("User",back_populates='blogs')

    def __repr__(self):
         return f"<Blog(title='{self.title}',slug='{self.slug}')>"