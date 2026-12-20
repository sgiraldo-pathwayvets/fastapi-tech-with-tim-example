import sqlite3
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Response

from library_api.database import get_db
from library_api.repository import create_book, delete_book, get_book, list_books, update_book
from library_api.schemas import BookCreate, BookRead, BookUpdate


router = APIRouter(prefix="/books", tags=["books"])
Database = Annotated[sqlite3.Connection, Depends(get_db)]


@router.post("", response_model=BookRead, status_code=201)
def create_library_book(book: BookCreate, connection: Database) -> dict[str, object]:
    return create_book(connection, book)


@router.get("", response_model=list[BookRead])
def read_books(connection: Database) -> list[dict[str, object]]:
    return list_books(connection)


@router.get("/{book_id}", response_model=BookRead)
def read_book(book_id: Annotated[int, Path(gt=0)], connection: Database) -> dict[str, object]:
    book = get_book(connection, book_id)
    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    return book


@router.put("/{book_id}", response_model=BookRead)
def replace_book(
    book_id: Annotated[int, Path(gt=0)],
    book: BookUpdate,
    connection: Database,
) -> dict[str, object]:
    updated_book = update_book(connection, book_id, book)
    if updated_book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    return updated_book


@router.delete("/{book_id}", status_code=204, response_class=Response)
def remove_book(book_id: Annotated[int, Path(gt=0)], connection: Database) -> Response:
    if not delete_book(connection, book_id):
        raise HTTPException(status_code=404, detail="Book not found")
    return Response(status_code=204)