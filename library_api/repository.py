import sqlite3

from library_api.schemas import BookCreate, BookUpdate


def _book_from_row(row: sqlite3.Row | None) -> dict[str, object] | None:
    if row is None:
        return None
    book = dict(row)
    book["available"] = bool(book["available"])
    return book


def create_book(connection: sqlite3.Connection, book: BookCreate) -> dict[str, object]:
    values = book.model_dump()
    cursor = connection.execute(
        """
        INSERT INTO books (title, author, isbn, published_year, genre, available)
        VALUES (:title, :author, :isbn, :published_year, :genre, :available)
        """,
        {**values, "available": int(values["available"])},
    )
    connection.commit()
    created_book = get_book(connection, cursor.lastrowid)
    assert created_book is not None
    return created_book


def list_books(connection: sqlite3.Connection) -> list[dict[str, object]]:
    rows = connection.execute("SELECT * FROM books ORDER BY id").fetchall()
    return [book for row in rows if (book := _book_from_row(row)) is not None]


def get_book(connection: sqlite3.Connection, book_id: int) -> dict[str, object] | None:
    row = connection.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()
    return _book_from_row(row)


def update_book(
    connection: sqlite3.Connection,
    book_id: int,
    book: BookUpdate,
) -> dict[str, object] | None:
    values = book.model_dump()
    cursor = connection.execute(
        """
        UPDATE books
        SET title = :title,
            author = :author,
            isbn = :isbn,
            published_year = :published_year,
            genre = :genre,
            available = :available
        WHERE id = :id
        """,
        {**values, "available": int(values["available"]), "id": book_id},
    )
    connection.commit()
    if cursor.rowcount == 0:
        return None
    return get_book(connection, book_id)


def delete_book(connection: sqlite3.Connection, book_id: int) -> bool:
    cursor = connection.execute("DELETE FROM books WHERE id = ?", (book_id,))
    connection.commit()
    return cursor.rowcount > 0