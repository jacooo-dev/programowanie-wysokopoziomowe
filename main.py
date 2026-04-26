from src.book import Book
from src.library import Library
from src.user import Librarian, Reader, User


def build_library() -> Library:
    """
    Create the initial library state with sample books and users.

    :return: A Library instance with seeded data.
    """
    books = [
        Book("Pan Tadeusz", "Adam Mickiewicz", total_quantity=3),
        Book("Lalka", "Boleslaw Prus", total_quantity=2),
        Book("Quo Vadis", "Henryk Sienkiewicz", total_quantity=1),
        Book("Ferdydurke", "Witold Gombrowicz", total_quantity=4),
        Book("Solaris", "Stanislaw Lem", total_quantity=2),
    ]
    users: list[User] = [
        Reader("jakub", "jakub123"),
        Reader("anna", "anna123"),
        Reader("piotr", "piotr123"),
        Librarian("admin", "admin123"),
    ]
    return Library(books, users)


def login_process(library: Library) -> User | None:
    """
    Login process for any user. Returns the authenticated user on success
    or None after 3 failed attempts.

    :param library: The Library instance used for authentication.
    :return: Authenticated User or None.
    """
    max_tries = 3

    for i in range(1, max_tries + 1):
        login = input("Login: ")
        password = input("Haslo: ")

        user = library.authenticate(login, password)
        if user is not None:
            print(f"\nZalogowano jako: {user.login} ({user.role})")
            return user

        left_tries = max_tries - i
        if left_tries > 0:
            print(f"Bledny login lub haslo. Pozostalo prob: {left_tries}\n")
        else:
            print("Przekroczono limit prob logowania. Koniec programu.")

    return None


def show_catalog(library: Library) -> None:
    """
    Display the catalog of books with their authors and available quantity.

    :param library: The Library instance.
    :return: None
    """
    print("\n--- Katalog ksiazek ---")
    print(f"{'Lp.':<5}{'Tytul':<25}{'Autor':<25}{'Dostepne'}")
    print("-" * 60)

    for i, b in enumerate(library.books, start=1):
        print(f"{i:<5}{b.title:<25}{b.author:<25}{b.available_quantity}")

    print()


def rent_book(library: Library, reader: Reader) -> None:
    """
    Prompt for a title and rent it for the given reader.

    :param library: The Library instance.
    :param reader: The reader renting the book.
    :return: None
    """
    title = input("Podaj tytul ksiazki do wypozyczenia: ")
    try:
        book = library.rent_book(reader, title)
        print(f'Wypozyczono: "{book.title}"')
    except (LookupError, ValueError) as e:
        print(f"Blad: {e}")


def return_book(library: Library, reader: Reader) -> None:
    """
    Prompt for a title and return it for the given reader.

    :param library: The Library instance.
    :param reader: The reader returning the book.
    :return: None
    """
    title = input("Podaj tytul ksiazki do zwrotu: ")
    try:
        book = library.return_book(reader, title)
        print(f'Zwrocono: "{book.title}"')
    except LookupError as e:
        print(f"Blad: {e}")


def my_rents(reader: Reader) -> None:
    """
    Show the list of books currently rented by the logged-in reader.

    :param reader: The reader whose rentals should be displayed.
    :return: None
    """
    if not reader.rented_books:
        print("\nNie masz zadnych wypozyczonych ksiazek.\n")
        return

    print(f"\n--- Twoje wypozyczenia ({reader.login}) ---")
    for i, book in enumerate(reader.rented_books, start=1):
        marker = " [prosba o przedluzenie]" if book in reader.extension_requests else ""
        print(f"  {i}. {book.title}{marker}")
    print()


def request_extension(library: Library, reader: Reader) -> None:
    """
    Prompt the reader for a rented title and submit an extension request.

    :param library: The Library instance.
    :param reader: The reader requesting an extension.
    :return: None
    """
    if not reader.rented_books:
        print("Nie masz zadnych wypozyczonych ksiazek do przedluzenia.")
        return

    title = input("Podaj tytul ksiazki do przedluzenia: ")
    try:
        request = library.request_extension(reader, title)
        print(f'Wyslano prosbe o przedluzenie ksiazki "{request.book.title}".')
    except (LookupError, ValueError) as e:
        print(f"Blad: {e}")


def show_all_rentals(library: Library) -> None:
    """
    Librarian view: list every active rental with the borrower's login.

    :param library: The Library instance.
    :return: None
    """
    rentals = library.all_rentals()
    if not rentals:
        print("\nBrak aktywnych wypozyczen.\n")
        return

    print("\n--- Wszystkie aktywne wypozyczenia ---")
    print(f"{'Lp.':<5}{'Tytul':<25}{'Autor':<25}{'Czytelnik'}")
    print("-" * 70)
    for i, (reader, book) in enumerate(rentals, start=1):
        print(f"{i:<5}{book.title:<25}{book.author:<25}{reader.login}")
    print()


def handle_extension_requests(library: Library) -> None:
    """
    Librarian view: list pending extension requests and let the librarian
    approve or reject them one at a time.

    :param library: The Library instance.
    :return: None
    """
    if not library.extension_queue:
        print("\nBrak oczekujacych prosb o przedluzenie.\n")
        return

    print("\n--- Oczekujace prosby o przedluzenie ---")
    for i, request in enumerate(library.extension_queue, start=1):
        print(f"  {i}. {request.reader.login} -> {request.book.title}")

    raw = input("Wybierz numer prosby (puste aby anulowac): ").strip()
    if not raw:
        return

    try:
        index = int(raw)
    except ValueError:
        print("Nieprawidlowy numer.")
        return

    action = input("Akcja - (a)kceptuj / (o)drzuc: ").strip().lower()
    try:
        if action == "a":
            request = library.approve_extension(index)
            print(f'Zaakceptowano przedluzenie "{request.book.title}" ({request.reader.login}).')
        elif action == "o":
            request = library.reject_extension(index)
            print(f'Odrzucono przedluzenie "{request.book.title}" ({request.reader.login}).')
        else:
            print("Nieznana akcja.")
    except IndexError as e:
        print(f"Blad: {e}")


def reader_menu(library: Library, reader: Reader) -> None:
    """
    Main loop for the reader role.

    :param library: The Library instance.
    :param reader: The currently logged-in reader.
    :return: None
    """
    while True:
        print("=== MENU CZYTELNIKA ===")
        print("1. Przegladaj katalog")
        print("2. Wypozycz ksiazke")
        print("3. Zwroc ksiazke")
        print("4. Moje wypozyczenia")
        print("5. Prosba o przedluzenie")
        print("6. Wyloguj")
        choice = input("Wybierz opcje (1-6): ")

        match choice:
            case "1": show_catalog(library)
            case "2": rent_book(library, reader)
            case "3": return_book(library, reader)
            case "4": my_rents(reader)
            case "5": request_extension(library, reader)
            case "6":
                print(f"Wylogowano uzytkownika: {reader.login}. Do zobaczenia!\n")
                return
            case _: print("Nieprawidlowa opcja. Sprobuj ponownie.\n")


def librarian_menu(library: Library, librarian: Librarian) -> None:
    """
    Main loop for the librarian role.

    :param library: The Library instance.
    :param librarian: The currently logged-in librarian.
    :return: None
    """
    while True:
        print("=== MENU BIBLIOTEKARZA ===")
        print("1. Przegladaj katalog")
        print("2. Lista wszystkich wypozyczen")
        print("3. Obsluga prosb o przedluzenie")
        print("4. Wyloguj")
        choice = input("Wybierz opcje (1-4): ")

        match choice:
            case "1": show_catalog(library)
            case "2": show_all_rentals(library)
            case "3": handle_extension_requests(library)
            case "4":
                print(f"Wylogowano uzytkownika: {librarian.login}. Do zobaczenia!\n")
                return
            case _: print("Nieprawidlowa opcja. Sprobuj ponownie.\n")


if __name__ == "__main__":
    print("=== BIBLIOTEKA ===\n")
    library = build_library()
    user = login_process(library)

    if isinstance(user, Reader):
        reader_menu(library, user)
    elif isinstance(user, Librarian):
        librarian_menu(library, user)
