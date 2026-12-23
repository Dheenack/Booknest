"""BookNest library model (Part B): exceptions, decorator, Book and Member classes."""
import functools
from abc import ABC, abstractmethod


# ---------- Exceptions ----------
class LibraryError(Exception):
    """Base class for all BookNest errors."""


class BookUnavailableError(LibraryError):
    """No copy of the book is available."""


class BorrowLimitError(LibraryError):
    """Member already holds the maximum number of books."""


class MemberNotFoundError(LibraryError):
    """No member with the given id."""


# ---------- Decorator ----------
def log_action(func):
    """Print '[LOG] <function name> called' before running the function."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        print(f"[LOG] {func.__name__} called")
        return func(*args, **kwargs)
    return wrapper


# ---------- Book ----------
class Book:
    total_books = 0  # class attribute: every Book ever created

    def __init__(self, isbn, title, author, genre, price, copies=1):
        self.isbn = isbn
        self.title = title
        self.author = author
        self.genre = genre
        self.price = price
        self._copies = copies        # protected by convention
        self._available = copies     # every copy starts on the shelf
        Book.total_books += 1

    @property
    def available(self):
        return self._available

    @available.setter
    def available(self, value):
        if value < 0 or value > self._copies:
            raise ValueError(
                f"available must be between 0 and {self._copies}, got {value}")
        self._available = value

    def describe(self):
        return (f"{self.title} by {self.author} [{self.genre}] "
                f"Rs.{self.price} - {self.available}/{self._copies} available")


# ---------- Members ----------
class Member(ABC):
    def __init__(self, member_id, name, email):
        self.member_id = member_id
        self.name = name
        self.email = email
        self.__loans = []            # private: name-mangled

    @property
    def loans(self):
        """A copy, so callers cannot change the member's real list."""
        return list(self.__loans)

    @property
    @abstractmethod
    def borrow_limit(self):
        """Maximum books held at once."""

    @abstractmethod
    def fine_per_day(self):
        """Fine in Rs. for each day a book is late."""

    def borrow(self, book):
        if len(self.__loans) >= self.borrow_limit:
            raise BorrowLimitError(
                f"{self.name} already holds {self.borrow_limit} books")
        if book.available == 0:
            raise BookUnavailableError(f"'{book.title}' has no available copy")
        book.available -= 1
        self.__loans.append(book)

    def return_book(self, book, days_late=0):
        """Take the book back and return the fine (Rs.)."""
        if book not in self.__loans:
            raise LibraryError(f"{self.name} has not borrowed '{book.title}'")
        self.__loans.remove(book)
        book.available += 1
        return days_late * self.fine_per_day()

    def describe(self):
        return (f"{self.name} ({self.member_id}) - {len(self.__loans)}/"
                f"{self.borrow_limit} books on loan")


class StudentMember(Member):
    @property
    def borrow_limit(self):
        return 3

    def fine_per_day(self):
        return 5


class StaffMember(Member):
    @property
    def borrow_limit(self):
        return 5

    def fine_per_day(self):
        return 2

    def describe(self):
        return super().describe() + " [Staff]"


# ---------- Library ----------
class Library:
    def __init__(self):
        self.books = {}              # isbn -> Book
        self.members = {}            # member_id -> Member
        self.total_fines = 0

    def add_books(self, *books):
        for book in books:
            self.books[book.isbn] = book

    def add_member(self, member, **details):
        """Register a member; extra details (e.g. city) become attributes."""
        for key, value in details.items():
            setattr(member, key, value)
        self.members[member.member_id] = member

    def _find_member(self, member_id):
        if member_id not in self.members:
            raise MemberNotFoundError(f"No member with id {member_id}")
        return self.members[member_id]

    def _find_book(self, isbn):
        if isbn not in self.books:
            raise BookUnavailableError(f"No book with ISBN {isbn} in the catalogue")
        return self.books[isbn]

    @log_action
    def borrow(self, member_id, isbn):
        member = self._find_member(member_id)
        member.borrow(self._find_book(isbn))

    @log_action
    def give_back(self, member_id, isbn, days_late=0):
        member = self._find_member(member_id)
        fine = member.return_book(self._find_book(isbn), days_late)
        self.total_fines += fine
        return fine

    def genre_titles(self):
        """{genre: [titles]} built with a dict comprehension."""
        return {genre: [b.title for b in self.books.values() if b.genre == genre]
                for genre in sorted({b.genre for b in self.books.values()})}

    def books_on_loan(self):
        """Generator of (member name, book title) for every book on loan."""
        for member in self.members.values():
            for book in member.loans:
                yield member.name, book.title


def print_report(items):
    """Duck typing: works for anything that has describe()."""
    for item in items:
        print(" -", item.describe())


def main():
    library = Library()
    library.add_books(
        Book("ISBN-1001", "Python Crash Path", "R. Menon", "Programming", 550, 2),
        Book("ISBN-1002", "Data Stories", "A. Iyer", "Data", 420, 1),
        Book("ISBN-1003", "The Silent River", "K. Das", "Fiction", 350, 3),
        Book("ISBN-1004", "Learning SQL Fast", "R. Menon", "Programming", 480, 2),
        Book("ISBN-1005", "Monsoon Letters", "S. Rao", "Fiction", 299, 1),
    )
    library.add_member(StudentMember("M101", "Anitha R", "anitha@example.com"),
                       city="Chennai")
    library.add_member(StaffMember("M102", "Bharath K", "bharath@example.com"),
                       city="Madurai")

    # A book with 0 copies: available cannot be set to 2
    empty = Book("ISBN-0000", "Empty Shelf", "N. Body", "Test", 100, copies=0)
    try:
        empty.available = 2
    except ValueError as error:
        print(f"Caught ValueError: {error}")

    actions = [
        ("borrow", "M101", "ISBN-1001"), ("borrow", "M101", "ISBN-1005"),
        ("borrow", "M102", "ISBN-1005"), ("borrow", "M101", "ISBN-1003"),
        ("borrow", "M101", "ISBN-1004"), ("borrow", "M999", "ISBN-1002"),
        ("return", "M101", "ISBN-1005", 4), ("borrow", "M102", "ISBN-1005"),
        ("return", "M102", "ISBN-1005", 3),
    ]
    failures = 0
    for action, member_id, isbn, *rest in actions:
        days_late = rest[0] if rest else 0
        try:
            if action == "borrow":
                library.borrow(member_id, isbn)
                print(f"OK: {member_id} borrowed {isbn}")
            else:
                fine = library.give_back(member_id, isbn, days_late)
                print(f"OK: {member_id} returned {isbn}, fine Rs.{fine}")
        except LibraryError as error:
            failures += 1
            print(f"FAILED ({type(error).__name__}): {error}")
        finally:
            print(f"   processed: {action} {member_id} {isbn}")
    print(f"\nFailed actions: {failures}")

    print("\nBook report:")
    print_report(library.books.values())
    print("\nMember report:")
    print_report(library.members.values())

    print("\nBooks on loan:")
    for name, title in library.books_on_loan():
        print(f" - {name}: {title}")

    print("\nTitles by genre:", library.genre_titles())

    cheap = list(filter(lambda b: b.price < 400, library.books.values()))
    print("Books under Rs.400:", [b.title for b in cheap])
    with_gst = list(map(lambda b: (b.title, round(b.price * 1.10, 2)),
                        library.books.values()))
    print("Prices with 10% GST:", with_gst)

    print(f"\nTotal fines: Rs.{library.total_fines}")
    print(f"Total Book objects created: {Book.total_books}")


if __name__ == "__main__":
    main()
