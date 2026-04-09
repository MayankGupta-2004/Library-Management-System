"""
library_service.py — Business logic for the Library Management System.

Handles:
  - Book inventory management (add, update, remove, search)
  - Member registration and management
  - Borrow / return / reserve workflows
  - Fine calculation
  - Reports and statistics
"""

import uuid
from datetime import date, datetime, timedelta
from typing import List, Optional, Tuple

from library import database as db
from library.models import (
    Book, BookStatus,
    Member, MemberStatus,
    Transaction, TransactionType,
)


# ─── Configuration ────────────────────────────────────────────────────────────

BORROW_DAYS = 14          # Default loan period
FINE_PER_DAY = 2.0        # ₹ per overdue day
RESERVE_HOLD_DAYS = 3     # Days a reservation is held


# ─── Helpers ──────────────────────────────────────────────────────────────────

def _new_id(prefix: str) -> str:
    return f"{prefix}-{uuid.uuid4().hex[:8].upper()}"


def _today() -> date:
    return date.today()


def _due_date(from_date: Optional[date] = None) -> str:
    base = from_date or _today()
    return (base + timedelta(days=BORROW_DAYS)).isoformat()


# ─── Book Management ──────────────────────────────────────────────────────────

def add_book(title: str, author: str, isbn: str, genre: str,
             year: int, copies: int = 1) -> Book:
    """Register a new book or add copies if the ISBN already exists."""
    books = db.load_books()

    # Check for duplicate ISBN
    for book in books.values():
        if book.isbn == isbn:
            book.total_copies += copies
            book.available_copies += copies
            if book.available_copies > 0:
                book.status = BookStatus.AVAILABLE
            db.save_books(books)
            return book

    book = Book(
        book_id=_new_id("BK"),
        title=title,
        author=author,
        isbn=isbn,
        genre=genre,
        year=year,
        total_copies=copies,
        available_copies=copies,
    )
    books[book.book_id] = book
    db.save_books(books)
    return book


def remove_book(book_id: str) -> Tuple[bool, str]:
    """Remove a book only if no copies are currently borrowed."""
    books = db.load_books()
    if book_id not in books:
        return False, f"Book '{book_id}' not found."
    book = books[book_id]
    if book.available_copies < book.total_copies:
        return False, f"Cannot remove: {book.total_copies - book.available_copies} copy/copies are currently borrowed."
    del books[book_id]
    db.save_books(books)
    return True, f"Book '{book.title}' removed successfully."


def update_book(book_id: str, **kwargs) -> Tuple[bool, str]:
    """Update editable fields of a book record."""
    books = db.load_books()
    if book_id not in books:
        return False, f"Book '{book_id}' not found."
    book = books[book_id]
    allowed = {"title", "author", "genre", "year"}
    for key, value in kwargs.items():
        if key in allowed:
            setattr(book, key, value)
    db.save_books(books)
    return True, f"Book '{book_id}' updated."


def search_books(query: str = "", genre: str = "",
                 available_only: bool = False) -> List[Book]:
    """Search books by title / author / ISBN, optionally filtered."""
    books = db.load_books()
    query = query.lower().strip()
    results = []
    for book in books.values():
        if available_only and book.available_copies == 0:
            continue
        if genre and book.genre.lower() != genre.lower():
            continue
        if query and not any([
            query in book.title.lower(),
            query in book.author.lower(),
            query in book.isbn,
        ]):
            continue
        results.append(book)
    return sorted(results, key=lambda b: b.title)


def get_book(book_id: str) -> Optional[Book]:
    return db.load_books().get(book_id)


# ─── Member Management ────────────────────────────────────────────────────────

def register_member(name: str, email: str, phone: str,
                    address: str, membership_type: str = "basic") -> Tuple[bool, str, Optional[Member]]:
    """Register a new library member."""
    if membership_type not in ("basic", "premium", "student"):
        return False, "Membership type must be basic, premium, or student.", None

    members = db.load_members()

    # Check for duplicate email
    for m in members.values():
        if m.email.lower() == email.lower():
            return False, f"Email '{email}' is already registered.", None

    member = Member(
        member_id=_new_id("MEM"),
        name=name,
        email=email,
        phone=phone,
        address=address,
        membership_type=membership_type,
    )
    members[member.member_id] = member
    db.save_members(members)
    return True, f"Member '{name}' registered with ID {member.member_id}.", member


def update_member(member_id: str, **kwargs) -> Tuple[bool, str]:
    members = db.load_members()
    if member_id not in members:
        return False, f"Member '{member_id}' not found."
    member = members[member_id]
    allowed = {"name", "phone", "address", "membership_type", "status"}
    for key, value in kwargs.items():
        if key in allowed:
            if key == "status":
                value = MemberStatus(value)
            setattr(member, key, value)
    db.save_members(members)
    return True, f"Member '{member_id}' updated."


def get_member(member_id: str) -> Optional[Member]:
    return db.load_members().get(member_id)


def search_members(query: str = "") -> List[Member]:
    query = query.lower().strip()
    members = db.load_members()
    results = []
    for m in members.values():
        if not query or any([
            query in m.name.lower(),
            query in m.email.lower(),
            query in m.member_id.lower(),
        ]):
            results.append(m)
    return sorted(results, key=lambda m: m.name)


# ─── Borrow / Return / Reserve ────────────────────────────────────────────────

def borrow_book(member_id: str, book_id: str) -> Tuple[bool, str]:
    """Issue a book to a member."""
    books = db.load_books()
    members = db.load_members()

    if book_id not in books:
        return False, f"Book '{book_id}' not found."
    if member_id not in members:
        return False, f"Member '{member_id}' not found."

    book = books[book_id]
    member = members[member_id]

    if member.status != MemberStatus.ACTIVE:
        return False, f"Member account is {member.status.value}. Cannot borrow."
    if member.fine_due > 0:
        return False, f"Member has an outstanding fine of ₹{member.fine_due:.2f}. Please clear it first."
    if len(member.books_borrowed) >= member.borrow_limit:
        return False, f"Borrow limit reached ({member.borrow_limit} books for {member.membership_type} membership)."
    if book.available_copies < 1:
        return False, f"No copies of '{book.title}' are currently available."

    # Update records
    book.available_copies -= 1
    if book.available_copies == 0:
        book.status = BookStatus.BORROWED
    member.books_borrowed.append(book_id)

    txn = Transaction(
        transaction_id=_new_id("TXN"),
        member_id=member_id,
        book_id=book_id,
        transaction_type=TransactionType.BORROW,
        due_date=_due_date(),
    )

    db.save_books(books)
    db.save_members(members)
    db.append_transaction(txn)

    return True, (
        f"'{book.title}' issued to {member.name}. "
        f"Due date: {txn.due_date}. Transaction ID: {txn.transaction_id}"
    )


def return_book(member_id: str, book_id: str) -> Tuple[bool, str]:
    """Process a book return and calculate any fine."""
    books = db.load_books()
    members = db.load_members()

    if book_id not in books:
        return False, f"Book '{book_id}' not found."
    if member_id not in members:
        return False, f"Member '{member_id}' not found."

    member = members[member_id]
    if book_id not in member.books_borrowed:
        return False, f"This book is not recorded as borrowed by member '{member_id}'."

    # Find the original borrow transaction to calculate the fine
    transactions = db.load_transactions()
    borrow_txn = None
    for txn in reversed(transactions):
        if (txn.member_id == member_id and txn.book_id == book_id
                and txn.transaction_type == TransactionType.BORROW
                and txn.return_date is None):
            borrow_txn = txn
            break

    fine = 0.0
    today_str = _today().isoformat()
    if borrow_txn and borrow_txn.due_date:
        due = date.fromisoformat(borrow_txn.due_date)
        overdue_days = (_today() - due).days
        if overdue_days > 0:
            fine = round(overdue_days * FINE_PER_DAY, 2)

    # Update records
    book = books[book_id]
    book.available_copies += 1
    book.status = BookStatus.AVAILABLE
    member.books_borrowed.remove(book_id)
    if fine > 0:
        member.fine_due = round(member.fine_due + fine, 2)

    # Mark original transaction as returned
    if borrow_txn:
        borrow_txn.return_date = today_str
        borrow_txn.fine_amount = fine
        db.save_transactions(transactions)

    # Record return transaction
    return_txn = Transaction(
        transaction_id=_new_id("TXN"),
        member_id=member_id,
        book_id=book_id,
        transaction_type=TransactionType.RETURN,
        return_date=today_str,
        fine_amount=fine,
    )
    db.save_books(books)
    db.save_members(members)
    db.append_transaction(return_txn)

    msg = f"'{book.title}' returned by {member.name}."
    if fine > 0:
        msg += f" Fine charged: ₹{fine:.2f} (overdue). Total fine due: ₹{member.fine_due:.2f}"
    return True, msg


def reserve_book(member_id: str, book_id: str) -> Tuple[bool, str]:
    """Reserve a book that is currently unavailable."""
    books = db.load_books()
    members = db.load_members()

    if book_id not in books:
        return False, f"Book '{book_id}' not found."
    if member_id not in members:
        return False, f"Member '{member_id}' not found."

    book = books[book_id]
    member = members[member_id]

    if book.available_copies > 0:
        return False, f"Book is currently available — you can borrow it directly."
    if member.status != MemberStatus.ACTIVE:
        return False, "Member account is not active."

    book.status = BookStatus.RESERVED
    txn = Transaction(
        transaction_id=_new_id("TXN"),
        member_id=member_id,
        book_id=book_id,
        transaction_type=TransactionType.RESERVE,
        due_date=(date.today() + timedelta(days=RESERVE_HOLD_DAYS)).isoformat(),
        notes="Reservation active",
    )
    db.save_books(books)
    db.append_transaction(txn)
    return True, f"'{book.title}' reserved for {member.name}. Hold expires: {txn.due_date}."


def pay_fine(member_id: str, amount: float) -> Tuple[bool, str]:
    """Record a fine payment for a member."""
    members = db.load_members()
    if member_id not in members:
        return False, f"Member '{member_id}' not found."
    member = members[member_id]
    if member.fine_due <= 0:
        return False, "No outstanding fine for this member."
    if amount <= 0:
        return False, "Payment amount must be positive."

    paid = min(amount, member.fine_due)
    member.fine_due = round(member.fine_due - paid, 2)
    if member.fine_due == 0 and member.status == MemberStatus.SUSPENDED:
        member.status = MemberStatus.ACTIVE

    db.save_members(members)
    return True, f"₹{paid:.2f} received. Remaining fine: ₹{member.fine_due:.2f}"


# ─── Reports ──────────────────────────────────────────────────────────────────

def report_inventory() -> dict:
    """Return a summary of the book inventory."""
    books = db.load_books()
    total_titles = len(books)
    total_copies = sum(b.total_copies for b in books.values())
    available = sum(b.available_copies for b in books.values())
    genres = {}
    for b in books.values():
        genres[b.genre] = genres.get(b.genre, 0) + 1
    return {
        "total_titles": total_titles,
        "total_copies": total_copies,
        "available_copies": available,
        "borrowed_copies": total_copies - available,
        "genres": genres,
    }


def report_overdue() -> List[dict]:
    """Return list of all overdue borrowings."""
    transactions = db.load_transactions()
    members = db.load_members()
    books = db.load_books()
    overdue = []
    today = _today()
    for txn in transactions:
        if (txn.transaction_type == TransactionType.BORROW
                and txn.return_date is None
                and txn.due_date):
            due = date.fromisoformat(txn.due_date)
            days_overdue = (today - due).days
            if days_overdue > 0:
                member = members.get(txn.member_id)
                book = books.get(txn.book_id)
                overdue.append({
                    "transaction_id": txn.transaction_id,
                    "member_name": member.name if member else "Unknown",
                    "member_id": txn.member_id,
                    "book_title": book.title if book else "Unknown",
                    "book_id": txn.book_id,
                    "due_date": txn.due_date,
                    "days_overdue": days_overdue,
                    "estimated_fine": round(days_overdue * FINE_PER_DAY, 2),
                })
    return sorted(overdue, key=lambda x: x["days_overdue"], reverse=True)


def report_member_history(member_id: str) -> List[Transaction]:
    """Return full transaction history for a member."""
    return [t for t in db.load_transactions() if t.member_id == member_id]


def report_popular_books(top_n: int = 10) -> List[dict]:
    """Return the most borrowed books."""
    transactions = db.load_transactions()
    books = db.load_books()
    counts: dict = {}
    for txn in transactions:
        if txn.transaction_type == TransactionType.BORROW:
            counts[txn.book_id] = counts.get(txn.book_id, 0) + 1
    ranked = sorted(counts.items(), key=lambda x: x[1], reverse=True)[:top_n]
    result = []
    for book_id, count in ranked:
        book = books.get(book_id)
        result.append({
            "book_id": book_id,
            "title": book.title if book else "Unknown",
            "author": book.author if book else "Unknown",
            "times_borrowed": count,
        })
    return result
