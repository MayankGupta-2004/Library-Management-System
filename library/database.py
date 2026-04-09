"""
database.py — JSON-based persistence layer
Handles reading and writing books, members, and transactions to disk.
"""

import json
import os
from typing import Dict, List, Optional

from library.models import Book, Member, Transaction


DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
BOOKS_FILE = os.path.join(DATA_DIR, "books.json")
MEMBERS_FILE = os.path.join(DATA_DIR, "members.json")
TRANSACTIONS_FILE = os.path.join(DATA_DIR, "transactions.json")


def _ensure_data_dir():
    os.makedirs(DATA_DIR, exist_ok=True)


def _read_json(filepath: str) -> list:
    if not os.path.exists(filepath):
        return []
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def _write_json(filepath: str, data: list):
    _ensure_data_dir()
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


# ─── Books ────────────────────────────────────────────────────────────────────

def load_books() -> Dict[str, Book]:
    records = _read_json(BOOKS_FILE)
    return {r["book_id"]: Book.from_dict(r) for r in records}


def save_books(books: Dict[str, Book]):
    _write_json(BOOKS_FILE, [b.to_dict() for b in books.values()])


# ─── Members ──────────────────────────────────────────────────────────────────

def load_members() -> Dict[str, Member]:
    records = _read_json(MEMBERS_FILE)
    return {r["member_id"]: Member.from_dict(r) for r in records}


def save_members(members: Dict[str, Member]):
    _write_json(MEMBERS_FILE, [m.to_dict() for m in members.values()])


# ─── Transactions ─────────────────────────────────────────────────────────────

def load_transactions() -> List[Transaction]:
    records = _read_json(TRANSACTIONS_FILE)
    return [Transaction.from_dict(r) for r in records]


def save_transactions(transactions: List[Transaction]):
    _write_json(TRANSACTIONS_FILE, [t.to_dict() for t in transactions])


def append_transaction(transaction: Transaction):
    """Append a single transaction without loading the full list into memory."""
    transactions = load_transactions()
    transactions.append(transaction)
    save_transactions(transactions)
