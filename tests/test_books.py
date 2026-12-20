import tempfile
import unittest
from pathlib import Path

from pydantic import ValidationError

from library_api.database import connect_db, init_db
from library_api.repository import create_book, delete_book, get_book, list_books, update_book
from library_api.schemas import BookCreate, BookUpdate


class BookRepositoryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temporary_directory.name) / "library.db"
        init_db(self.database_path)
        self.connection = connect_db(self.database_path)

    def tearDown(self) -> None:
        self.connection.close()
        self.temporary_directory.cleanup()

    def test_create_list_update_and_delete_book(self) -> None:
        created = create_book(
            self.connection,
            BookCreate(
                title="  The Hobbit  ",
                author="J.R.R. Tolkien",
                isbn="9780547928227",
                published_year=1937,
                genre="Fantasy",
            ),
        )

        self.assertEqual(created["title"], "The Hobbit")
        self.assertIs(created["available"], True)
        self.assertEqual(list_books(self.connection), [created])
        self.assertEqual(get_book(self.connection, created["id"]), created)

        updated = update_book(
            self.connection,
            created["id"],
            BookUpdate(
                title="The Hobbit: Revised",
                author="J.R.R. Tolkien",
                isbn="9780547928227",
                published_year=1937,
                genre="Fantasy",
                available=False,
            ),
        )
        self.assertIsNotNone(updated)
        self.assertEqual(updated["title"], "The Hobbit: Revised")
        self.assertIs(updated["available"], False)

        self.assertTrue(delete_book(self.connection, created["id"]))
        self.assertEqual(list_books(self.connection), [])
        self.assertIsNone(get_book(self.connection, created["id"]))

    def test_update_and_delete_missing_book(self) -> None:
        missing_book = BookUpdate(title="Missing", author="Author")
        self.assertIsNone(update_book(self.connection, 99, missing_book))
        self.assertFalse(delete_book(self.connection, 99))

    def test_book_schema_rejects_blank_title_and_invalid_year(self) -> None:
        with self.assertRaises(ValidationError):
            BookCreate(title="  ", author="Author")

        with self.assertRaises(ValidationError):
            BookCreate(title="Title", author="Author", published_year=10000)


if __name__ == "__main__":
    unittest.main()