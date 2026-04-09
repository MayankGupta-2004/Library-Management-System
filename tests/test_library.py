"""
tests/test_library.py — Unit tests for the Library Management System
Run with: python -m pytest tests/ -v
"""

import os
import sys
import json
import shutil
import pytest
from unittest.mock import patch

# Point DATA_DIR to a temp folder so tests don't touch real data
TEST_DATA_DIR = os.path.join(os.path.dirname(__file__), "_test_data")
os.environ["LMS_DATA_DIR"] = TEST_DATA_DIR  # picked up in database.py below

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

# Patch DATA_DIR before importing database
import library.database as _db
_db.DATA_DIR        = TEST_DATA_DIR
_db.BOOKS_FILE      = os.path.join(TEST_DATA_DIR, "books.json")
_db.MEMBERS_FILE    = os.path.join(TEST_DATA_DIR, "members.json")
_db.TRANSACTIONS_FILE = os.path.join(TEST_DATA_DIR, "transactions.json")

import library as lib


# ─── Fixtures ─────────────────────────────────────────────────────────────────

@pytest.fixture(autouse=True)
def clean_data():
    """Wipe test data before every test."""
    if os.path.exists(TEST_DATA_DIR):
        shutil.rmtree(TEST_DATA_DIR)
    os.makedirs(TEST_DATA_DIR, exist_ok=True)
    yield
    shutil.rmtree(TEST_DATA_DIR, ignore_errors=True)


def make_book(**kwargs):
    defaults = dict(title="Test Book", author="Author A", isbn="000-test",
                    genre="Tech", year=2024, copies=2)
    defaults.update(kwargs)
    return lib.add_book(**defaults)


def make_member(**kwargs):
    defaults = dict(name="Test User", email="test@test.com",
                    phone="0000000000", address="Delhi",
                    membership_type="basic")
    defaults.update(kwargs)
    _, _, member = lib.register_member(**defaults)
    return member


# ─── Book Tests ───────────────────────────────────────────────────────────────

class TestBooks:
    def test_add_book(self):
        book = make_book()
        assert book.book_id.startswith("BK-")
        assert book.total_copies == 2
        assert book.available_copies == 2

    def test_add_book_duplicate_isbn_adds_copies(self):
        b1 = make_book(isbn="999-dup", copies=2)
        b2 = make_book(isbn="999-dup", copies=3)
        assert b1.book_id == b2.book_id      # same record updated
        assert b2.total_copies == 5
        assert b2.available_copies == 5

    def test_remove_book(self):
        book = make_book()
        ok, msg = lib.remove_book(book.book_id)
        assert ok
        assert lib.get_book(book.book_id) is None

    def test_remove_nonexistent(self):
        ok, msg = lib.remove_book("BK-FAKE")
        assert not ok

    def test_remove_borrowed_book_blocked(self):
        book = make_book()
        member = make_member()
        lib.borrow_book(member.member_id, book.book_id)
        ok, msg = lib.remove_book(book.book_id)
        assert not ok
        assert "borrowed" in msg.lower()

    def test_search_by_title(self):
        make_book(title="Python Basics", isbn="001")
        make_book(title="Java Basics", isbn="002")
        results = lib.search_books("python")
        assert len(results) == 1
        assert results[0].title == "Python Basics"

    def test_search_available_only(self):
        b1 = make_book(isbn="a01", copies=1)
        b2 = make_book(isbn="a02", copies=1)
        m  = make_member()
        lib.borrow_book(m.member_id, b1.book_id)
        results = lib.search_books(available_only=True)
        ids = [b.book_id for b in results]
        assert b1.book_id not in ids
        assert b2.book_id in ids


# ─── Member Tests ─────────────────────────────────────────────────────────────

class TestMembers:
    def test_register_member(self):
        m = make_member()
        assert m is not None
        assert m.member_id.startswith("MEM-")

    def test_duplicate_email_rejected(self):
        make_member(email="dup@test.com")
        ok, msg, _ = lib.register_member("Other", "dup@test.com", "", "", "basic")
        assert not ok

    def test_invalid_membership_type(self):
        ok, msg, _ = lib.register_member("X", "x@x.com", "", "", "vip")
        assert not ok

    def test_borrow_limit_basic(self):
        m = make_member(membership_type="basic")
        assert m.borrow_limit == 3

    def test_borrow_limit_premium(self):
        m = make_member(membership_type="premium", email="p@p.com")
        assert m.borrow_limit == 7

    def test_search_members(self):
        make_member(name="Riya Sharma", email="riya@s.com")
        results = lib.search_members("riya")
        assert len(results) == 1


# ─── Transaction Tests ────────────────────────────────────────────────────────

class TestTransactions:
    def test_borrow_and_return(self):
        book = make_book()
        member = make_member()
        ok, msg = lib.borrow_book(member.member_id, book.book_id)
        assert ok
        assert "issued" in msg.lower()

        updated_book = lib.get_book(book.book_id)
        assert updated_book.available_copies == 1

        ok2, msg2 = lib.return_book(member.member_id, book.book_id)
        assert ok2
        updated_book2 = lib.get_book(book.book_id)
        assert updated_book2.available_copies == 2

    def test_borrow_unavailable_book(self):
        book = make_book(copies=1)
        m1 = make_member(email="m1@t.com")
        m2 = make_member(email="m2@t.com")
        lib.borrow_book(m1.member_id, book.book_id)
        ok, msg = lib.borrow_book(m2.member_id, book.book_id)
        assert not ok
        assert "available" in msg.lower()

    def test_borrow_limit_enforced(self):
        member = make_member(membership_type="basic")
        for i in range(3):
            b = make_book(isbn=f"lim-{i}", copies=1)
            lib.borrow_book(member.member_id, b.book_id)
        extra = make_book(isbn="lim-extra", copies=1)
        ok, msg = lib.borrow_book(member.member_id, extra.book_id)
        assert not ok
        assert "limit" in msg.lower()

    def test_return_not_borrowed(self):
        book = make_book()
        member = make_member()
        ok, msg = lib.return_book(member.member_id, book.book_id)
        assert not ok

    def test_reserve_available_book_blocked(self):
        book = make_book()
        member = make_member()
        ok, msg = lib.reserve_book(member.member_id, book.book_id)
        assert not ok
        assert "available" in msg.lower()

    def test_reserve_unavailable_book(self):
        book = make_book(copies=1)
        m1 = make_member(email="r1@t.com")
        m2 = make_member(email="r2@t.com")
        lib.borrow_book(m1.member_id, book.book_id)
        ok, msg = lib.reserve_book(m2.member_id, book.book_id)
        assert ok

    def test_fine_on_return_with_suspended_member(self):
        member = make_member()
        # Manually set a fine and confirm pay_fine works
        member.fine_due = 10.0
        from library import database as ddb
        members = ddb.load_members()
        members[member.member_id] = member
        ddb.save_members(members)

        ok, msg = lib.pay_fine(member.member_id, 10.0)
        assert ok
        updated = lib.get_member(member.member_id)
        assert updated.fine_due == 0.0

    def test_borrow_with_outstanding_fine_blocked(self):
        book = make_book()
        member = make_member()
        from library import database as ddb
        members = ddb.load_members()
        members[member.member_id].fine_due = 5.0
        ddb.save_members(members)
        ok, msg = lib.borrow_book(member.member_id, book.book_id)
        assert not ok
        assert "fine" in msg.lower()


# ─── Report Tests ─────────────────────────────────────────────────────────────

class TestReports:
    def test_inventory_report(self):
        make_book(isbn="r01")
        make_book(isbn="r02")
        r = lib.report_inventory()
        assert r["total_titles"] == 2

    def test_overdue_report_empty(self):
        assert lib.report_overdue() == []

    def test_popular_books(self):
        b = make_book()
        m = make_member()
        lib.borrow_book(m.member_id, b.book_id)
        popular = lib.report_popular_books()
        assert len(popular) >= 1
        assert popular[0]["book_id"] == b.book_id

    def test_member_history(self):
        b = make_book()
        m = make_member()
        lib.borrow_book(m.member_id, b.book_id)
        history = lib.report_member_history(m.member_id)
        assert len(history) == 1
