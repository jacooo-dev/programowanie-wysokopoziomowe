from dataclasses import dataclass

from src.book import Book
from src.user import Librarian, Reader, User


@dataclass
class ExtensionRequest:
    """
    A pending extension request placed in the library queue.

    :param reader: The reader who requested the extension.
    :param book: The book the extension is requested for.
    """

    reader: Reader
    book: Book


class Library:
    """
    Stores all books and users and exposes the business logic of the
    library: authentication, searching, renting, returning and
    handling of book extension requests.

    :param books: Initial list of Book instances.
    :param users: Initial list of User instances.
    """

    def __init__(self, books: list[Book], users: list[User]) -> None:
        self._books = books
        self._users = users
        self._extension_queue: list[ExtensionRequest] = []

    @property
    def books(self) -> list[Book]:
        return self._books

    @property
    def users(self) -> list[User]:
        return self._users

    @property
    def extension_queue(self) -> list[ExtensionRequest]:
        return self._extension_queue

    def authenticate(self, login: str, password: str) -> User | None:
        """
        Return the user matching the given login and password, or None
        if there is no match.

        :param login: User login.
        :param password: User password.
        :return: Authenticated User instance or None.
        """
        for user in self._users:
            if user.login == login and user.check_password(password):
                return user
        return None

    def find_book(self, title: str) -> Book | None:
        """
        Find a book by title (case-insensitive).

        :param title: Book title to look up.
        :return: Matching Book or None if no book matches.
        """
        for book in self._books:
            if book.title.lower() == title.lower():
                return book
        return None

    def rent_book(self, reader: Reader, title: str) -> Book:
        """
        Rent a book to the given reader by title. Decreases the book's
        available quantity and adds it to the reader's rented list.

        :param reader: The reader renting the book.
        :param title: Title of the book to rent.
        :return: The rented Book instance.
        :raises LookupError: If the book is not found.
        :raises ValueError: If no copies are available or the reader
            already rents this book.
        """
        book = self.find_book(title)
        if book is None:
            raise LookupError(f'Book "{title}" not found')
        if book in reader.rented_books:
            raise ValueError(f'You already rent "{book.title}"')

        book.take_copy()
        reader.add_rented_book(book)
        return book

    def return_book(self, reader: Reader, title: str) -> Book:
        """
        Return a previously rented book.

        :param reader: The reader returning the book.
        :param title: Title of the book to return.
        :return: The returned Book instance.
        :raises LookupError: If the reader does not have such a rental.
        """
        for book in reader.rented_books:
            if book.title.lower() == title.lower():
                book.return_copy()
                reader.remove_rented_book(book)
                reader.remove_extension_request(book)
                self._extension_queue = [
                    r for r in self._extension_queue
                    if not (r.reader is reader and r.book is book)
                ]
                return book
        raise LookupError(f'You do not have "{title}" rented')

    def request_extension(self, reader: Reader, title: str) -> ExtensionRequest:
        """
        Place an extension request for a book the reader currently rents.

        :param reader: The reader requesting the extension.
        :param title: Title of the rented book.
        :return: The created ExtensionRequest.
        :raises LookupError: If the reader does not rent that book.
        :raises ValueError: If an extension was already requested.
        """
        book = None
        for b in reader.rented_books:
            if b.title.lower() == title.lower():
                book = b
                break
        if book is None:
            raise LookupError(f'You do not have "{title}" rented')

        reader.add_extension_request(book)
        request = ExtensionRequest(reader=reader, book=book)
        self._extension_queue.append(request)
        return request

    def all_rentals(self) -> list[tuple[Reader, Book]]:
        """
        Return a flat list of (reader, book) pairs for every active rental.
        Used by the librarian view.
        """
        result: list[tuple[Reader, Book]] = []
        for user in self._users:
            if isinstance(user, Reader):
                for book in user.rented_books:
                    result.append((user, book))
        return result

    def _pop_request(self, index: int) -> ExtensionRequest:
        """Internal helper: remove and return a request by 1-based index."""
        if index < 1 or index > len(self._extension_queue):
            raise IndexError("Invalid request number")
        return self._extension_queue.pop(index - 1)

    def approve_extension(self, index: int) -> ExtensionRequest:
        """
        Approve the extension request at the given 1-based index.
        Currently this just removes it from the queue and from the
        reader's pending requests.
        """
        request = self._pop_request(index)
        request.reader.remove_extension_request(request.book)
        return request

    def reject_extension(self, index: int) -> ExtensionRequest:
        """
        Reject the extension request at the given 1-based index.
        Removes it from the queue and from the reader's pending requests.
        """
        request = self._pop_request(index)
        request.reader.remove_extension_request(request.book)
        return request
