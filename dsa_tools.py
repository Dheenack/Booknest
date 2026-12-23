"""BookNest DSA tools (Part C). Big-O is stated in each docstring (n = input size)."""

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
