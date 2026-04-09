"""
models.py — Core data models for the Library Management System
"""

from dataclasses import dataclass, field
from datetime import datetime, date
from enum import Enum
from typing import Optional


class BookStatus(Enum):
    AVAILABLE = "available"
    BORROWED = "borrowed"
    RESERVED = "reserved"


class MemberStatus(Enum):
    ACTIVE = "active"
    SUSPENDED = "suspended"
    EXPIRED = "expired"


class TransactionType(Enum):
    BORROW = "borrow"
    RETURN = "return"
    RESERVE = "reserve"
    CANCEL_RESERVE = "cancel_reserve"


@dataclass
class Book:
    book_id: str
    title: str
    author: str
    isbn: str
    genre: str
    year: int
    total_copies: int
    available_copies: int
    status: BookStatus = BookStatus.AVAILABLE
    added_on: str = field(default_factory=lambda: date.today().isoformat())

    def to_dict(self) -> dict:
        return {
            "book_id": self.book_id,
            "title": self.title,
            "author": self.author,
            "isbn": self.isbn,
            "genre": self.genre,
            "year": self.year,
            "total_copies": self.total_copies,
            "available_copies": self.available_copies,
            "status": self.status.value,
            "added_on": self.added_on,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Book":
        data = data.copy()
        data["status"] = BookStatus(data.get("status", "available"))
        return cls(**data)

    def __str__(self) -> str:
        return (
            f"[{self.book_id}] '{self.title}' by {self.author} "
            f"({self.year}) — {self.available_copies}/{self.total_copies} available"
        )


@dataclass
class Member:
    member_id: str
    name: str
    email: str
    phone: str
    address: str
    membership_type: str          # "basic" | "premium" | "student"
    status: MemberStatus = MemberStatus.ACTIVE
    books_borrowed: list = field(default_factory=list)   # list of book_ids currently held
    joined_on: str = field(default_factory=lambda: date.today().isoformat())
    fine_due: float = 0.0

    @property
    def borrow_limit(self) -> int:
        limits = {"basic": 3, "premium": 7, "student": 5}
        return limits.get(self.membership_type, 3)

    def to_dict(self) -> dict:
        return {
            "member_id": self.member_id,
            "name": self.name,
            "email": self.email,
            "phone": self.phone,
            "address": self.address,
            "membership_type": self.membership_type,
            "status": self.status.value,
            "books_borrowed": self.books_borrowed,
            "joined_on": self.joined_on,
            "fine_due": self.fine_due,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Member":
        data = data.copy()
        data["status"] = MemberStatus(data.get("status", "active"))
        return cls(**data)

    def __str__(self) -> str:
        return (
            f"[{self.member_id}] {self.name} | {self.membership_type.capitalize()} "
            f"| Books: {len(self.books_borrowed)}/{self.borrow_limit} "
            f"| Fine: ₹{self.fine_due:.2f}"
        )


@dataclass
class Transaction:
    transaction_id: str
    member_id: str
    book_id: str
    transaction_type: TransactionType
    transaction_date: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))
    due_date: Optional[str] = None
    return_date: Optional[str] = None
    fine_amount: float = 0.0
    notes: str = ""

    def to_dict(self) -> dict:
        return {
            "transaction_id": self.transaction_id,
            "member_id": self.member_id,
            "book_id": self.book_id,
            "transaction_type": self.transaction_type.value,
            "transaction_date": self.transaction_date,
            "due_date": self.due_date,
            "return_date": self.return_date,
            "fine_amount": self.fine_amount,
            "notes": self.notes,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Transaction":
        data = data.copy()
        data["transaction_type"] = TransactionType(data["transaction_type"])
        return cls(**data)

    def __str__(self) -> str:
        return (
            f"[{self.transaction_id}] {self.transaction_type.value.upper()} | "
            f"Member: {self.member_id} | Book: {self.book_id} | {self.transaction_date}"
        )
