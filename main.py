books: list[dict] = [
    {"title": "Pan Tadeusz", "author": "Adam Mickiewicz", "quantity": 3},
    {"title": "Lalka", "author": "Boleslaw Prus", "quantity": 2},
    {"title": "Quo Vadis", "author": "Henryk Sienkiewicz", "quantity": 1},
    {"title": "Ferdydurke", "author": "Witold Gombrowicz", "quantity": 4},
    {"title": "Solaris", "author": "Stanislaw Lem", "quantity": 2},
]

users: list[dict] = [
    {"login": "jakub", "password": "jakub123", "role": "czytelnik"},
    {"login": "anna", "password": "anna123", "role": "czytelnik"},
    {"login": "piotr", "password": "piotr123", "role": "czytelnik"},
]

rents: dict[str, list[str]] = {
    "jakub": [],
    "anna": [],
    "piotr": [],
}


def login_process() -> str | None:
    """
    Login process for the user. Returns the login on success or None after 3 failed attempts.

    :return: The login of the user if successful, or None if the maximum number of attempts is exceeded.
    """
    max_tries = 3

    for i in range(1, max_tries + 1):
        login = input("Login: ")
        password = input("Haslo: ")

        for u in users:
            if u["login"] == login and u["password"] == password:
                print(f"\nZalogowano jako: {login}")
                return login

        left_tries = max_tries - i
        if left_tries > 0:
            print(f"Bledny login lub haslo. Pozostalo prob: {left_tries}\n")
        else:
            print("Przekroczono limit prob logowania. Koniec programu.")

    return None


def show_catalog() -> None:
    """
    Displays the catalog of books with their authors and available quantity

    :return: None
    """
    print("\n--- Katalog ksiazek ---")
    print(f"{'Lp.':<5}{'Tytul':<25}{'Autor':<25}{'Dostepne'}")
    print("-" * 60)

    for i, b in enumerate(books, start=1):
        print(f"{i:<5}{b['title']:<25}{b['author']:<25}{b['quantity']}")

    print()


def rent_book(login: str) -> None:
    """
    Rent a book - decreases the quantity and adds to the user's list

    :param login: str - The login of the user renting the book
    :return: None
    """
    title = input("Podaj tytul ksiazki do wypozyczenia: ")

    for b in books:
        if b["title"].lower() == title.lower():
            if b["quantity"] > 0:
                b["quantity"] -= 1
                rents[login].append(b["title"])
                print(f"Wypozyczono: \"{b['title']}\"")
            else:
                print(f"Brak dostepnych sztuk ksiazki \"{b['title']}\".")
            return

    print(f"Nie znaleziono ksiazki o tytule \"{title}\".")


def my_rents(login: str) -> None:
    """
    Show the list of books rented by the logged-in user

    :param login: str - The login of the user
    :return: None
    """
    lista = rents[login]

    if not lista:
        print("\nNie masz zadnych wypozyczonych ksiazek.\n")
        return

    print(f"\n--- Twoje wypozyczenia ({login}) ---")
    for i, title in enumerate(lista, start=1):
        print(f"  {i}. {title}")
    print()


def show_menu() -> str:
    """
    Show the main menu and return the user's choice

    :return: str - The user's menu choice
    """
    print("=== MENU GLOWNE ===")
    print("1. Przegladaj katalog")
    print("2. Wypozycz ksiazke")
    print("3. Moje wypozyczenia")
    print("4. Wyloguj")
    wybor = input("Wybierz opcje (1-4): ")
    return wybor


def handle_menu(login: str) -> None:
    """
    The main loop for the menu - runs until a logout option is selected

    :param login: str - The login of the currently logged-in user
    :return: None
    """
    while True:
        wybor = show_menu()

        match wybor:
            case "1": show_catalog()
            case "2": rent_book(login)
            case "3": my_rents(login)
            case "4":
                print(f"Wylogowano uzytkownika: {login}. Do zobaczenia!\n")
                break
            case _: print("Nieprawidlowa opcja. Sprobuj ponownie.\n")


if __name__ == "__main__":
    print("=== BIBLIOTEKA ===\n")
    is_logged_in = login_process()

    if is_logged_in:
        handle_menu(is_logged_in)
