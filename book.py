from collections import deque #this is used to implement the FIFO waitlist for the Book class
from typing import Dict, List, Optional #this is used for type hinting in the Book class


class Book:
    """Encapsulates a Book record, FIFO waitlist, and borrow counter.""" #this class is for the books in the library.

    def __init__(self, title: str, author: str, isbn: str, genre: str,
                 is_available: bool = True, waitlist: Optional[List[str]] = None,
                 borrow_count: int = 0):
        self.__title = title.strip() #this is the title of the book, stripped of leading and trailing whitespace
        self.__author = author.strip() #this is the author of the book, stripped of leading and trailing whitespace
        self.__isbn = isbn.strip() #this is the ISBN of the book, stripped of leading and trailing whitespace
        self.__genre = genre.strip() #this is the genre of the book, stripped of leading and trailing whitespace
        self.__is_available = bool(is_available) #this indicates whether the book is currently available for borrowing or not.
        self.__waitlist = deque(waitlist or []) #this is a deque that holds the member IDs of those waiting to borrow a book.
        self.__borrow_count = max(0, int(borrow_count)) #this is the number of times the book has been borrowed. 

    @property #this is the title of the book, stripped of leading and trailing whitespace
    def title(self) -> str: return self.__title
    @property #this is the author of the book, stripped of leading and trailing whitespace
    def author(self) -> str: return self.__author
    @property #this is the ISBN of the book, stripped of leading and trailing whitespace
    def isbn(self) -> str: return self.__isbn
    @property #this is the genre of the book, stripped of leading and trailing whitespace
    def genre(self) -> str: return self.__genre
    @property #this indicates whether the book is currently available for borrowing (True) or checked out (False)
    def is_available(self) -> bool: return self.__is_available
    @property #this represents the availability status of the book as a string
    def status(self) -> str: return "Available" if self.__is_available else "Checked Out"
    @property #this is the number of times the book has been borrowed, initialized to a non-negative integer value (0 if a negative value is provided)
    def borrow_count(self) -> int: return self.__borrow_count
    @property #this is the list of member IDs on the waitlist
    def waitlist(self) -> List[str]: return list(self.__waitlist)
    @property #this is a string representation of the waitlist
    def waitlist_text(self) -> str:
        return f"{len(self.__waitlist)} ({' -> '.join(self.__waitlist)})" if self.__waitlist else "Empty" #this returns a string representation of the waitlist.

    def update(self, title: str, author: str, genre: str) -> None: #this method updates the title, author, and genre of the book. 
        if not (title.strip() and author.strip() and genre.strip()): #this checks if any of the title, author, or genre fields are blank after stripping whitespace
            raise ValueError("Title, Author, and Genre cannot be blank.") #this raises a ValueError if any of the title, author, or genre fields are blank after stripping whitespace
        self.__title, self.__author, self.__genre = title.strip(), author.strip(), genre.strip() #this updates the title, author, and genre of a book with the new values.

    def set_borrowed(self) -> None: #this method is what lends the book to a member.
        self.__is_available = False
        self.__borrow_count += 1

    def set_returned(self) -> None: #this method sets the book's availability status to True (indicating it is returned) and decrements the borrow count by 1.
        self.__is_available = True

    def join_waitlist(self, member_id: str) -> int: #this method adds a member to the waitlist for the book.
        if self.__is_available:
            raise ValueError("Book is available; borrow it directly.")
        if member_id in self.__waitlist:
            raise ValueError(f"Member {member_id} is already in the waitlist.")
        self.__waitlist.append(member_id)
        return len(self.__waitlist)

    def leave_waitlist(self, member_id: str) -> None: #this method removes a member from the waitlist for the book.
        if member_id not in self.__waitlist:
            raise ValueError(f"Member {member_id} is not in this waitlist.")
        self.__waitlist.remove(member_id)

    def pop_waitlist(self) -> Optional[str]: #this method removes and returns the first member from the waitlist for the book.
        return self.__waitlist.popleft() if self.__waitlist else None

    def to_dict(self) -> Dict: #this method returns a dictionary representation of the book's attributes.
        return {
            "title": self.__title, "author": self.__author, "isbn": self.__isbn,
            "genre": self.__genre, "is_available": self.__is_available,
            "waitlist": list(self.__waitlist), "borrow_count": self.__borrow_count,
        }
