from collections import defaultdict #this is used to create a dictionary that provides a default value for non-existent keys.
import os #this is used to interact with the operating system.
import pprint #this is used to pretty-print data structures.
from typing import Dict, List, Optional, Set, Tuple #this is used for type hinting in the LibraryManager class.

from book import Book #this is used to import the Book class, which represents individual book records in the library system.
from member import Member #this is used to import the Member class.

# --- BEGIN EMBEDDED DATA ---
EMBEDDED_BOOKS = [   {   'author': 'George Orwell',
        'borrow_count': 7,
        'genre': 'Dystopian Fiction',
        'is_available': True,
        'isbn': '978-0451524935',
        'title': '1984',
        'waitlist': []},
    {   'author': 'Harper Lee',
        'borrow_count': 5,
        'genre': 'Classic Literature',
        'is_available': True,
        'isbn': '978-0061120084',
        'title': 'To Kill a Mockingbird',
        'waitlist': []},
    {   'author': 'Frank Herbert',
        'borrow_count': 14,
        'genre': 'Science Fiction',
        'is_available': False,
        'isbn': '978-0441172719',
        'title': 'Dune',
        'waitlist': []}]

EMBEDDED_MEMBERS = [   {   'borrowed_books': ['978-0441172719'],
        'fines': 2.5,
        'member_id': 'M001',
        'name': 'Alice Johnson'},
    {   'borrowed_books': [],
        'fines': 0.0,
        'member_id': 'M002',
        'name': 'Bob Smith'}]
# --- END EMBEDDED DATA ---


class LibraryManager: #this class manages the library system. 
    """Handles library CRUD, O(1) indexed search, circulation, waitlists, analytics, and persistence."""

    START_MARK = "# --- BEGIN EMBEDDED DATA ---"
    END_MARK = "# --- END EMBEDDED DATA ---"

    def __init__(self, data_file_path: str = __file__): #this constructor initializes the LibraryManager with a path to the data file.
        self.__path = os.path.abspath(data_file_path)
        self.__books: Dict[str, Book] = {}
        self.__members: Dict[str, Member] = {}
        self.__indexes: Dict[str, Dict[str, Set[str]]] = {
            "Title": defaultdict(set), "Author": defaultdict(set),
            "Genre": defaultdict(set), "Availability": defaultdict(set),
        }
        self.__load()

    def __rebuild_indexes(self) -> None: #this method rebuilds the indexes for fast O(1) search.
        for idx in self.__indexes.values():
            idx.clear()
        for b in self.__books.values():
            self.__indexes["Title"][b.title.lower()].add(b.isbn)
            self.__indexes["Author"][b.author.lower()].add(b.isbn)
            self.__indexes["Genre"][b.genre.lower()].add(b.isbn)
            self.__indexes["Availability"][b.status.lower()].add(b.isbn)

    def __load(self) -> None: #this method loads the library data from the embedded lists and initializes the indexes.
        self.__books = {b["isbn"]: Book(**b) for b in EMBEDDED_BOOKS}
        self.__members = {m["member_id"]: Member(**m) for m in EMBEDDED_MEMBERS}
        self.__rebuild_indexes()

    def __save(self) -> None: #this method saves the current state of the library data back to the source file, replacing the embedded data block with the updated book and member information.
        try:
            with open(self.__path, "r", encoding="utf-8") as f:
                src = f.read()
            s, e = src.find(self.START_MARK), src.find(self.END_MARK)
            if s == -1 or e == -1 or s >= e:
                raise RuntimeError("Data markers corrupted in source file.")
            books_str = pprint.pformat([b.to_dict() for b in self.__books.values()], indent=4)
            members_str = pprint.pformat([m.to_dict() for m in self.__members.values()], indent=4)
            block = f"{self.START_MARK}\nEMBEDDED_BOOKS = {books_str}\n\nEMBEDDED_MEMBERS = {members_str}\n"
            with open(self.__path, "w", encoding="utf-8") as f:
                f.write(src[:s] + block + src[e:])
        except OSError as err:
            raise IOError(f"Failed to persist data: {err}")

    # --- Book CRUD & O(1) Indexed Search ---
    def add_book(self, title: str, author: str, isbn: str, genre: str) -> None: #this method adds a new book to the library.
        if not (title.strip() and author.strip() and isbn.strip() and genre.strip()):
            raise ValueError("All book fields are required.")
        clean_isbn = isbn.strip()
        if clean_isbn in self.__books:
            raise ValueError(f"ISBN '{clean_isbn}' already exists.")
        self.__books[clean_isbn] = Book(title, author, clean_isbn, genre)
        self.__rebuild_indexes()
        self.__save()

    def update_book(self, isbn: str, title: str, author: str, genre: str) -> None: #this method updates an existing book in the library.
        self.get_book(isbn).update(title, author, genre)
        self.__rebuild_indexes()
        self.__save()

    def delete_book(self, isbn: str) -> None: #this method deletes a book from the library.
        book = self.get_book(isbn)
        if not book.is_available:
            raise ValueError("Cannot delete a checked-out book.")
        del self.__books[isbn]
        self.__rebuild_indexes()
        self.__save()

    def get_book(self, isbn: str) -> Book: #this method retrieves a book from the library by its ISBN.
        if isbn not in self.__books:
            raise KeyError(f"Book ISBN '{isbn}' not found.")
        return self.__books[isbn]

    def search_books(self, query: str = "", field: str = "All Fields") -> List[Book]: #this method searches for books in the library based on a query string and a specified field.
        q = query.strip().lower()
        if not q or (field == "Availability" and q == "all"):
            return list(self.__books.values())
        if field == "ISBN":
            if query.strip() in self.__books:
                return [self.__books[query.strip()]]
            return [b for b in self.__books.values() if q in b.isbn.lower()]
        if field in self.__indexes:
            if q in self.__indexes[field]:
                return [self.__books[i] for i in self.__indexes[field][q]]
            attr_map = {"Title": "title", "Author": "author", "Genre": "genre", "Availability": "status"}
            return [b for b in self.__books.values() if q in getattr(b, attr_map[field]).lower()]
        return [
            b for b in self.__books.values()
            if any(q in v.lower() for v in (b.title, b.author, b.isbn, b.genre, b.status))
        ]

    # --- Member CRUD ---
    def add_member(self, member_id: str, name: str, fines_str: str = "0") -> None: #this method adds a new member to the library. 
        cid, cname = member_id.strip(), name.strip()
        if not (cid and cname):
            raise ValueError("Member ID and Name are required.")
        if cid in self.__members:
            raise ValueError(f"Member ID '{cid}' already exists.")
        try:
            fines = float(fines_str) if fines_str.strip() else 0.0
        except ValueError:
            raise ValueError("Fines must be a valid number.")
        self.__members[cid] = Member(cid, cname, [], fines)
        self.__save()

    def update_member(self, member_id: str, name: str) -> None: #this method updates the name of an existing member in the library.
        self.get_member(member_id).update_name(name)
        self.__save()

    def delete_member(self, member_id: str) -> None: #this method deletes a member from the library.
        m = self.get_member(member_id)
        if m.borrowed or m.fines > 0:
            raise ValueError("Member still has borrowed books or unpaid fines.")
        for b in self.__books.values():
            if member_id in b.waitlist:
                b.leave_waitlist(member_id)
        del self.__members[member_id]
        self.__save()

    def get_member(self, member_id: str) -> Member: #this method retrieves a member from the library by their member ID.
        if member_id not in self.__members:
            raise KeyError(f"Member '{member_id}' not found.")
        return self.__members[member_id]

    def adjust_fine(self, member_id: str, amount: float, is_payment: bool) -> None: #this method adjusts the fine amount for a member.
        self.get_member(member_id).adjust_fine(amount, is_payment)
        self.__save()

    def search_members(self, query: str = "") -> List[Member]: #this method searches for members in the library based on a query string.
        q = query.strip().lower()
        if not q:
            return list(self.__members.values())
        return [
            m for m in self.__members.values()
            if q in m.member_id.lower() or q in m.name.lower() or any(q in i.lower() for i in m.borrowed)
        ]

    # --- Circulation & Automated Waitlists ---
    def borrow_book(self, member_id: str, isbn: str) -> None: #this method allows a member to borrow a book from the library.
        member, book = self.get_member(member_id), self.get_book(isbn)
        if not book.is_available:
            raise ValueError("Book is checked out. Join the waitlist instead.")
        book.set_borrowed()
        member.borrow(isbn)
        self.__rebuild_indexes()
        self.__save()

    def return_book(self, member_id: str, isbn: str) -> Optional[Member]: #this method allows a member to return a borrowed book to the library.
        member, book = self.get_member(member_id), self.get_book(isbn)
        member.return_book(isbn)
        assigned: Optional[Member] = None
        while book.waitlist:
            next_id = book.pop_waitlist()
            if next_id and next_id in self.__members:
                assigned = self.__members[next_id]
                assigned.borrow(isbn)
                book.set_borrowed()
                break
        if not assigned:
            book.set_returned()
        self.__rebuild_indexes()
        self.__save()
        return assigned

    def join_waitlist(self, member_id: str, isbn: str) -> int: #this method allows a member to join the waitlist for a book that is currently checked out. 
        member, book = self.get_member(member_id), self.get_book(isbn)
        if isbn in member.borrowed:
            raise ValueError("Member currently has this book checked out.")
        pos = book.join_waitlist(member_id)
        self.__save()
        return pos

    def leave_waitlist(self, member_id: str, isbn: str) -> None: #this method allows a member to leave the waitlist for a book. 
        self.get_book(isbn).leave_waitlist(member_id)
        self.__save()

    def get_loans(self) -> List[Tuple[str, str, str, str]]: #this method retrieves a list of all current loans in the library. 
        return [
            (m.member_id, m.name, i, self.__books[i].title if i in self.__books else "Unknown")
            for m in self.__members.values() for i in m.borrowed
        ]

    def get_waitlists(self) -> List[Tuple[str, str, int, str, str]]: #this method retrieves a list of all active waitlists in the library.
        return [
            (b.isbn, b.title, pos, mid, self.__members[mid].name if mid in self.__members else "Unknown")
            for b in self.__books.values() for pos, mid in enumerate(b.waitlist, 1)
        ]

    # --- Analytics ---
    def get_most_borrowed(self) -> List[Tuple[int, Book, float]]: #this method retrieves a list of the most borrowed books in the library.
        ranked = sorted(self.__books.values(), key=lambda b: (-b.borrow_count, b.title.lower()))
        total = sum(b.borrow_count for b in ranked)
        return [(i, b, round((b.borrow_count / total * 100) if total else 0.0, 1)) for i, b in enumerate(ranked, 1)]
