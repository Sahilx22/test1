from contextlib import asynccontextmanager

from fastapi import FastAPI


from app.db.database import Base, engine
from app.routes.auth import router as auth_router
from app.routes.tasks import router as task_router
from middleware import LoggingMiddleware


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Task Management System",
    description="Role-based task management for Managers and Developers",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(LoggingMiddleware)
app.include_router(auth_router)
app.include_router(task_router)

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
