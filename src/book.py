class Book:
    """
    Represents a book in the library.

    :param title: The book's title.
    :param author: The book's author.
    :param total_quantity: Total number of copies the library owns.
    :param available_quantity: Number of copies currently available to rent.
        Defaults to total_quantity.
    """

    def __init__(
        self,
        title: str,
        author: str,
        total_quantity: int,
        available_quantity: int | None = None,
    ) -> None:
        if total_quantity < 0:
            raise ValueError("total_quantity cannot be negative")

        self._title = title
        self._author = author
        self._total_quantity = total_quantity
        self._available_quantity = (
            total_quantity if available_quantity is None else available_quantity
        )

        if self._available_quantity < 0 or self._available_quantity > self._total_quantity:
            raise ValueError("available_quantity out of range")

    @property
    def title(self) -> str:
        return self._title

    @property
    def author(self) -> str:
        return self._author

    @property
    def total_quantity(self) -> int:
        return self._total_quantity

    @property
    def available_quantity(self) -> int:
        return self._available_quantity

    @property
    def rented_count(self) -> int:
        """Number of copies currently rented out."""
        return self._total_quantity - self._available_quantity

    def is_available(self) -> bool:
        """Return True if at least one copy is available to rent."""
        return self._available_quantity > 0

    def take_copy(self) -> None:
        """Decrease available quantity by 1 when a copy is rented."""
        if self._available_quantity <= 0:
            raise ValueError(f'No copies of "{self._title}" available')
        self._available_quantity -= 1

    def return_copy(self) -> None:
        """Increase available quantity by 1 when a copy is returned."""
        if self._available_quantity >= self._total_quantity:
            raise ValueError(f'All copies of "{self._title}" already in stock')
        self._available_quantity += 1

    def __str__(self) -> str:
        return (
            f'"{self._title}" by {self._author} '
            f"({self._available_quantity}/{self._total_quantity} available)"
        )
