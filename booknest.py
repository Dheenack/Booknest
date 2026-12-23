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
