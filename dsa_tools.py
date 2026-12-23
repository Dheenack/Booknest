"""BookNest DSA tools (Part C). Big-O is stated in each docstring (n = input size)."""

from collections import deque

BOOKS = [
    {"isbn": "ISBN-1001", "title": "Python Crash Path",    "author": "R. Menon", "genre": "Programming", "price": 550},
    {"isbn": "ISBN-1002", "title": "Data Stories",         "author": "A. Iyer",  "genre": "Data",        "price": 420},
    {"isbn": "ISBN-1003", "title": "The Silent River",     "author": "K. Das",   "genre": "Fiction",     "price": 350},
    {"isbn": "ISBN-1004", "title": "Learning SQL Fast",    "author": "R. Menon", "genre": "Programming", "price": 480},
    {"isbn": "ISBN-1005", "title": "Monsoon Letters",      "author": "S. Rao",   "genre": "Fiction",     "price": 299},
    {"isbn": "ISBN-1006", "title": "Algorithms Made Easy", "author": "P. Nair",  "genre": "Programming", "price": 650},
    {"isbn": "ISBN-1007", "title": "Never Odd or Even",    "author": "T. Bose",  "genre": "Fiction",     "price": 380},
    {"isbn": "ISBN-1008", "title": "Cloud Basics",         "author": "A. Iyer",  "genre": "Data",        "price": 520},
    {"isbn": "ISBN-1009", "title": "Python for Data",      "author": "M. Khan",  "genre": "Data",        "price": 600},
    {"isbn": "ISBN-1010", "title": "Hill Station Tales",   "author": "K. Das",   "genre": "Fiction",     "price": 310},
]


# ---------- C1 Searching ----------
def linear_search(items, target):
    """Index of target, or -1. Time O(n), space O(1)."""
    for index, item in enumerate(items):
        if item == target:
            return index
    return -1


def binary_search(sorted_items, target):
    """Return (index or -1, steps). Needs sorted input. Time O(log n), space O(1)."""
    low, high, steps = 0, len(sorted_items) - 1, 0
    while low <= high:
        steps += 1
        mid = (low + high) // 2
        if sorted_items[mid] == target:
            return mid, steps
        if sorted_items[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1, steps


# ---------- C2 Sorting ----------
def insertion_sort(items, trace=False):
    """Sorted copy; with trace=True prints the list after every pass.
    Time O(n^2) worst/average, O(n) best; space O(1) extra (O(n) for the copy)."""
    data = list(items)
    for i in range(1, len(data)):
        key = data[i]
        j = i - 1
        while j >= 0 and data[j] > key:
            data[j + 1] = data[j]
            j -= 1
        data[j + 1] = key
        if trace:
            print(f"  pass {i}: {data}")
    return data


def sort_books_by_genre_then_price(books):
    """Genre A-Z, then price highest first. Time O(n log n), space O(n)."""
    return sorted(books, key=lambda b: (b["genre"], -b["price"]))


# ---------- C3 Two pointers ----------
def is_palindrome_title(title):
    """Ignore case, spaces and punctuation; two pointers, no reversing.
    Time O(n), space O(1)."""
    left, right = 0, len(title) - 1
    while left < right:
        if not title[left].isalnum():
            left += 1
        elif not title[right].isalnum():
            right -= 1
        elif title[left].lower() != title[right].lower():
            return False
        else:
            left += 1
            right -= 1
    return True


# ---------- C4 Hashing ----------
def genre_frequency(books):
    """{genre: count}. Time O(n), space O(g) for g genres."""
    counts = {}
    for book in books:
        counts[book["genre"]] = counts.get(book["genre"], 0) + 1
    return counts


def find_duplicates(isbns):
    """Sorted list of values that appear more than once. Time O(n), space O(n)."""
    seen, duplicates = set(), set()
    for isbn in isbns:
        if isbn in seen:
            duplicates.add(isbn)
        seen.add(isbn)
    return sorted(duplicates)


def two_sum_budget(books, budget):
    """Two titles whose prices add up exactly to budget, or None. One pass.
    Time O(n), space O(n)."""
    seen = {}  # price -> title
    for book in books:
        needed = budget - book["price"]
        if needed in seen:
            return seen[needed], book["title"]
        seen[book["price"]] = book["title"]
    return None


def group_by_author(books):
    """{author: [titles]}. Time O(n), space O(n)."""
    groups = {}
    for book in books:
        groups.setdefault(book["author"], []).append(book["title"])
    return groups


# ---------- C5 Stack and queue ----------
class UndoStack:
    """LIFO stack on a list. push/pop/peek/is_empty are O(1) (pop/push at the end)."""

    def __init__(self):
        self._items = []

    def push(self, action):
        self._items.append(action)

    def pop(self):
        if self.is_empty():
            raise IndexError("UndoStack is empty: nothing to undo")
        return self._items.pop()

    def peek(self):
        if self.is_empty():
            raise IndexError("UndoStack is empty: nothing to peek at")
        return self._items[-1]

    def is_empty(self):
        return not self._items


class Waitlist:
    """FIFO reservation queue on collections.deque.
    join/next_member are O(1) (popleft); a list's pop(0) would be O(n)."""

    def __init__(self):
        self._queue = deque()

    def join(self, member):
        self._queue.append(member)

    def next_member(self):
        if not self._queue:
            raise IndexError("Waitlist is empty: no one is waiting")
        return self._queue.popleft()

    def length(self):
        return len(self._queue)


if __name__ == "__main__":
    isbns = [b["isbn"] for b in BOOKS]

    print("C1 Searching")
    for target in ("ISBN-1008", "ISBN-2000"):
        print(f"  linear_search({target}) = {linear_search(isbns, target)}")
        print(f"  binary_search({target}) = {binary_search(isbns, target)}  (index, steps)")

    print("C2 Sorting")
    print("  insertion_sort trace for [7, 3, 9, 1, 5]:")
    print("  result:", insertion_sort([7, 3, 9, 1, 5], trace=True))
    print("  books by genre A-Z, price high to low:")
    for b in sort_books_by_genre_then_price(BOOKS):
        print(f"    {b['genre']:<12} {b['price']:>4}  {b['title']}")

    print("C3 Palindromes")
    for t in ("Never Odd or Even", "Monsoon Letters", "Step on no pets!"):
        print(f"  is_palindrome_title({t!r}) = {is_palindrome_title(t)}")

    print("C4 Hashing")
    print("  genre_frequency:", genre_frequency(BOOKS))
    print("  find_duplicates:", find_duplicates(isbns + ["ISBN-1003", "ISBN-1008", "ISBN-1003"]))
    for budget in (900, 1000, 100):
        print(f"  two_sum_budget({budget}) = {two_sum_budget(BOOKS, budget)}")
    print("  group_by_author:", group_by_author(BOOKS))

    print("C5 Stack and queue")
    undo = UndoStack()
    for action in ("add book", "edit member", "delete loan"):
        undo.push(action)
    print("  peek:", undo.peek(), "| pop:", undo.pop(), "| is_empty:", undo.is_empty())
    undo.pop()
    undo.pop()
    try:
        undo.pop()
    except IndexError as error:
        print("  empty stack error:", error)
    waitlist = Waitlist()
    for member in ("M103", "M104", "M106"):
        waitlist.join(member)
    print("  waitlist length:", waitlist.length(), "| next:", waitlist.next_member(),
          "| length now:", waitlist.length())
    waitlist.next_member()
    waitlist.next_member()
    try:
        waitlist.next_member()
    except IndexError as error:
        print("  empty waitlist error:", error)
