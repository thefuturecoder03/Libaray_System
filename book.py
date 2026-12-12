from collections import deque
from typing import Dict, List, Optional


class Book:
    """Encapsulates a Book record, FIFO waitlist, and borrow counter."""

    def __init__(self, title: str, author: str, isbn: str, genre: str,
                 is_available: bool = True, waitlist: Optional[List[str]] = None,
                 borrow_count: int = 0):
        self.__title = title.strip()
        self.__author = author.strip()
        self.__isbn = isbn.strip()
        self.__genre = genre.strip()
        self.__is_available = bool(is_available)
        self.__waitlist = deque(waitlist or [])
        self.__borrow_count = max(0, int(borrow_count))

    @property
    def title(self) -> str: return self.__title
    @property
    def author(self) -> str: return self.__author
    @property
    def isbn(self) -> str: return self.__isbn
    @property
    def genre(self) -> str: return self.__genre
    @property
    def is_available(self) -> bool: return self.__is_available
    @property
    def status(self) -> str: return "Available" if self.__is_available else "Checked Out"
    @property
    def borrow_count(self) -> int: return self.__borrow_count
    @property
    def waitlist(self) -> List[str]: return list(self.__waitlist)
    @property
    def waitlist_text(self) -> str:
        return f"{len(self.__waitlist)} ({' -> '.join(self.__waitlist)})" if self.__waitlist else "Empty"

    def update(self, title: str, author: str, genre: str) -> None:
        if not (title.strip() and author.strip() and genre.strip()):
            raise ValueError("Title, Author, and Genre cannot be blank.")
        self.__title, self.__author, self.__genre = title.strip(), author.strip(), genre.strip()

    def set_borrowed(self) -> None:
        self.__is_available = False
        self.__borrow_count += 1

    def set_returned(self) -> None:
        self.__is_available = True

    def join_waitlist(self, member_id: str) -> int:
        if self.__is_available:
            raise ValueError("Book is available; borrow it directly.")
        if member_id in self.__waitlist:
            raise ValueError(f"Member {member_id} is already in the waitlist.")
        self.__waitlist.append(member_id)
        return len(self.__waitlist)

    def leave_waitlist(self, member_id: str) -> None:
        if member_id not in self.__waitlist:
            raise ValueError(f"Member {member_id} is not in this waitlist.")
        self.__waitlist.remove(member_id)

    def pop_waitlist(self) -> Optional[str]:
        return self.__waitlist.popleft() if self.__waitlist else None

    def to_dict(self) -> Dict:
        return {
            "title": self.__title, "author": self.__author, "isbn": self.__isbn,
            "genre": self.__genre, "is_available": self.__is_available,
            "waitlist": list(self.__waitlist), "borrow_count": self.__borrow_count,
        }
