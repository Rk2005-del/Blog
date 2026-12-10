from fastapi import FastAPI,Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from datetime import datetime, timezone
import time

from app.database.base import Base
from app.database.session import engine
from app.core.logger import Logger
from app.core.exceptions import AppException,ErrorResponse
from app.api import user_routes,blog_routes

# create database and made a session 
Base.metadata.create_all(bind=engine)

# here we creates async functions
@asynccontextmanager
async def lifetime(app:FastAPI):
    Logger.info("Starting up the application...")
    yield
    Logger.info(f"Application Shutdown.")

app=FastAPI(
    title="Fastapi Application",
    description="A central FastApi Application with structured logging and error handling",
    version="1.0.0",
    lifespan=lifetime
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
    )
app.include_router(user_routes.router,prefix="/user",tags=["users"])
app.include_router(blog_routes.router,prefix="/blogs",tags=["Blogs"])
@app.middleware("http")
async def log_request(request:Request,call_next):
    start_time=time.time()
    response=await call_next(request)
    duration=time.time()-start_time
    Logger.info(f"{request.method} {request.url}- {response.status_code}-{duration:.2f}")
    return response

@app.exception_handler(AppException)
async def app_exception_handler(request:Request,exc:AppException):
    Logger.error(f"AppException:{exc.error_type}-{exc.error_response}- Details:{exc.details}")
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
              status_code=exc.status_code,
              error_type=exc.error_type,
              message=exc.message,
              details=exc.details
        ).model_dump()
    )

@app.exception_handler(Exception)
async def general_exception_handler(request:Request,exc:Exception):
    Logger.error(f"Unhandled exception :{str(exc)}",exc_info=True)
    return JSONResponse(
        status_code=500,
        content= ErrorResponse(
              status_code=500,
              error_type="InternalServerError",
              message="An unexpected error occured"
        ).model_dump()

        
    )

@app.get("/health",tags=["health"])
def health_check():
    return {"status":"healthy","timestamp":datetime.now(timezone.utc).isoformat()}

if __name__=="__main__":
    import uvicorn
    uvicorn.run(app,host="0.0.0.0",port=8000)
