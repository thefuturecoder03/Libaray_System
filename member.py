from typing import Dict, List, Optional #this is used for type hinting in the Member class


class Member: #this class represents a library member with their ID, name, borrowed books, and fines.
    """Encapsulates a Member record, borrowed ISBN list, and fines."""

    def __init__(self, member_id: str, name: str,
                 borrowed_books: Optional[List[str]] = None, fines: float = 0.0):
        if fines < 0:
            raise ValueError("Fines cannot be negative.")
        self.__id = member_id.strip()
        self.__name = name.strip()
        self.__borrowed = list(borrowed_books or [])
        self.__fines = round(float(fines), 2)

    @property
    def member_id(self) -> str: return self.__id
    @property
    def name(self) -> str: return self.__name
    @property
    def borrowed(self) -> List[str]: return list(self.__borrowed)
    @property
    def borrowed_text(self) -> str:
        return f"{len(self.__borrowed)} ({', '.join(self.__borrowed)})" if self.__borrowed else "None"
    @property
    def fines(self) -> float: return self.__fines

    def update_name(self, name: str) -> None: #updates the member's name after validating that it is not blank.
        if not name.strip():
            raise ValueError("Member name cannot be blank.")
        self.__name = name.strip()

    def borrow(self, isbn: str) -> None: #this allows for books to be borrowed from the libarary.
        if isbn in self.__borrowed:
            raise ValueError(f"Member already has ISBN {isbn}.")
        self.__borrowed.append(isbn)

    def return_book(self, isbn: str) -> None: #this allows for books to be returned to the library.
        if isbn not in self.__borrowed:
            raise ValueError(f"Member does not hold ISBN {isbn}.")
        self.__borrowed.remove(isbn)

    def adjust_fine(self, amount: float, is_payment: bool = False) -> None: #this allows for fines to be updated.
        if amount <= 0:
            raise ValueError("Amount must be greater than zero.")
        if is_payment and amount > self.__fines:
            raise ValueError("Payment exceeds current fine balance.")
        self.__fines = round(self.__fines + (-amount if is_payment else amount), 2) 

    def to_dict(self) -> Dict: #this method is used to convert the member's information into a dictionary format for easy access and manipulation.
        return {
            "member_id": self.__id, "name": self.__name,
            "borrowed_books": list(self.__borrowed), "fines": self.__fines,
        }
