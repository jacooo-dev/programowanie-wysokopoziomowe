from src.book import Book


class User:
    """
    Base class for any user of the library.

    :param login: Unique user login.
    :param password: User's password (kept as a protected attribute).
    :param role: User role string, e.g. "reader" or "librarian".
    """

    def __init__(self, login: str, password: str, role: str) -> None:
        if not login:
            raise ValueError("login cannot be empty")
        if not password:
            raise ValueError("password cannot be empty")

        self._login = login
        self._password = password
        self._role = role

    @property
    def login(self) -> str:
        return self._login

    @property
    def role(self) -> str:
        return self._role

    def check_password(self, password: str) -> bool:
        """Return True if the given password matches the stored one."""
        return self._password == password


class Reader(User):
    """
    A library reader. Owns the list of currently rented books and
    the list of books for which they requested an extension.

    :param login: Unique user login.
    :param password: User's password.
    """

    def __init__(self, login: str, password: str) -> None:
        super().__init__(login, password, role="reader")
        self._rented_books: list[Book] = []
        self._extension_requests: list[Book] = []

    @property
    def rented_books(self) -> list[Book]:
        return self._rented_books

    @property
    def extension_requests(self) -> list[Book]:
        return self._extension_requests

    def add_rented_book(self, book: Book) -> None:
        """Append a book to the reader's rented list."""
        self._rented_books.append(book)

    def remove_rented_book(self, book: Book) -> None:
        """Remove a book from the reader's rented list."""
        if book not in self._rented_books:
            raise ValueError(f'Book "{book.title}" is not rented by {self._login}')
        self._rented_books.remove(book)

    def add_extension_request(self, book: Book) -> None:
        """Add a book to the reader's pending extension requests."""
        if book in self._extension_requests:
            raise ValueError(f'Extension for "{book.title}" already requested')
        self._extension_requests.append(book)

    def remove_extension_request(self, book: Book) -> None:
        """Remove a book from the reader's pending extension requests."""
        if book in self._extension_requests:
            self._extension_requests.remove(book)


class Librarian(User):
    """
    A library staff member. Has permission to view all rentals
    and to handle extension requests.

    :param login: Unique user login.
    :param password: User's password.
    """

    def __init__(self, login: str, password: str) -> None:
        super().__init__(login, password, role="librarian")
