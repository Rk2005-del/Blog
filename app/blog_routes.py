from fastapi import APIRouter, Depends, status, Query, HTTPException
from sqlalchemy.orm import Session
import re

from sqlalchemy.exc import IntegrityError
from app.api.deps import get_db, get_current_user
from app.schemas.blog import BlogCreate, BlogUpdate, PaginatedResponse, BlogOut, DeleteBlogResponse
from app.models.blog import Blog
from app.core.logger import Logger
from app.core.exceptions import ConflictException, NotFoundException,AuthenticationException,ValidationException

router = APIRouter(tags=["Blogs"])

# slug generated and stored
def generate_slug(title: str, db: Session) -> str:
    """Generate a unique slug from title, appending number if duplicate exists."""
    base_slug = title.lower()
    base_slug = re.sub(r'[^a-z0-9]+', '-', base_slug)
    base_slug = base_slug.strip('-')

    # Check for duplicates and append number if needed
    slug = base_slug
    counter = 1
    while db.query(Blog).filter(Blog.slug == slug).first():
        slug = f"{base_slug}-{counter}"
        counter += 1
    return slug

@router.get("/blog",response_model=PaginatedResponse)
def get_blog(
    skip:int=Query(0,ge=0),
    limit:int=Query(10,ge=1,le=100),
    db:Session=Depends(get_db)
):
    total=db.query(Blog).count()
    blogs=db.query(Blog).offset(skip).limit(limit).all()
    blog_items=[BlogOut.model_validate(blog) for blog in blogs]
    return PaginatedResponse(
        total=total,
        items=blog_items,
        skip=skip,
        limit=limit,
        has_more=(skip+limit)<total
    )
@router.post("/blog", response_model=BlogOut, status_code=status.HTTP_201_CREATED)
def create_blog(blog: BlogCreate, db: Session = Depends(get_db), user=Depends(get_current_user)) -> BlogOut:
    slug = generate_slug(blog.title, db)
    new_blog = Blog(
        title=blog.title,
        content=blog.content,
        author_id=user.id,
        slug=slug
    )
    db.add(new_blog)
    try:
        db.commit()
        db.refresh(new_blog)
    except IntegrityError:
        db.rollback()
        Logger.error(f"Blog creation failed due to slug conflict: {slug}")
        raise ConflictException("A blog with this title already exists")
    return BlogOut.model_validate(new_blog)


@router.put("/blog/{blog_id}", response_model=BlogOut)
def update_blog(
    blog_id: int,
    blog: BlogUpdate,
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
) -> BlogOut:
    if not user:
        raise AuthenticationException("Authentication required to update the post")
    updated_blog = db.query(Blog).filter(Blog.id == blog_id).first()
    if not updated_blog:
        Logger.warning(f"Blog with id {blog_id} not found for update")
        raise ValidationException(f"Blog with id {blog_id} not found")

    # Check if user owns the blog
    if updated_blog.author_id != user.id:
        Logger.warning(f"User {user.id} attempted to update blog {blog_id} owned by {blog.author_id}")
        raise AuthenticationException(status_code=403, detail="Not authorized to update this blog")

    # Only update slug if title is provided and changed
    if blog.title and blog.title != updated_blog.title:
        slug=generate_slug(blog.title, db)
        updated_blog.title=blog.title
        updated_blog.slug=slug

    if blog.content:
        updated_blog.content=blog.content

    try:
        db.commit()
        db.refresh(updated_blog)
    except IntegrityError:
        db.rollback()
        Logger.error(f"Blog update failed due to slug conflict for blog {blog_id}")
        raise ConflictException("A blog with this title already exists")

    Logger.info(f"Blog {blog_id} updated by user {user.id}")
    return BlogOut.model_validate(updated_blog)


@router.delete("/blog/{blog_id}", response_model=DeleteBlogResponse)
def delete_blog(blog_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)) -> DeleteBlogResponse:
    blog = db.query(Blog).filter(Blog.id == blog_id).first()
    if not blog:
        Logger.warning(f"Blog with id {blog_id} not found for deletion")
        raise NotFoundException(f"Blog with id {blog_id} not found")

    # Optional: Check if user owns the blog
    if blog.author_id != user.id:
        Logger.warning(f"User {user.id} attempted to delete blog {blog_id} owned by {blog.author_id}")
        raise HTTPException(status_code=403, detail="Not authorized to delete this blog")

    db.delete(blog)
    db.commit()
    Logger.info(f"Blog {blog_id} deleted by user {user.id}")
    return DeleteBlogResponse(message="Blog deleted successfully", deletedblog=BlogOut.model_validate(blog))