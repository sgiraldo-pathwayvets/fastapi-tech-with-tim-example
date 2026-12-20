# Library API

A modular FastAPI CRUD API for library books. Book data is stored in the root-level SQLite database `library.db` by default; the database and table are created automatically when the app starts.

## Run

```bash
uv sync
uv run uvicorn main:app --reload
```

Open the interactive API documentation at <http://127.0.0.1:8000/docs>.

Set `LIBRARY_DATABASE_PATH` to use a different local SQLite file. The parent directory is created automatically.

## Endpoints

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/books` | List books |
| `POST` | `/books` | Add a book |
| `GET` | `/books/{book_id}` | Get a book |
| `PUT` | `/books/{book_id}` | Replace a book |
| `DELETE` | `/books/{book_id}` | Delete a book |

Book fields are `title`, `author`, `isbn` (optional), `published_year` (optional), `genre` (optional), and `available` (defaults to `true`).

Run the persistence and schema tests with `uv run python -m unittest`.