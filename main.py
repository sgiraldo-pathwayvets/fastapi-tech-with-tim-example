from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from library_api.database import init_db
from library_api.routes.books import router as books_router


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    init_db()
    yield


app = FastAPI(
    title="Library API",
    description="A CRUD API for managing a library's books.",
    version="1.0.0",
    lifespan=lifespan,
)
app.include_router(books_router)


@app.get("/", tags=["health"])
def root() -> dict[str, str]:
    return {"message": "Library API is running", "docs": "/docs"}
