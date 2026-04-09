"""
seed_data.py — Populate the library with realistic demo data.
Run once before first use: python seed_data.py
"""

import library as lib


def seed():
    print("Seeding demo data...")

    # ── Books ──────────────────────────────────────────────────────────────────
    books = [
        ("Clean Code", "Robert C. Martin", "978-0132350884", "Technology", 2008, 3),
        ("The Pragmatic Programmer", "David Thomas", "978-0135957059", "Technology", 2019, 2),
        ("Python Crash Course", "Eric Matthes", "978-1718502703", "Technology", 2023, 4),
        ("Deep Learning", "Ian Goodfellow", "978-0262035613", "AI/ML", 2016, 2),
        ("Hands-On Machine Learning", "Aurélien Géron", "978-1098125974", "AI/ML", 2022, 3),
        ("The Alchemist", "Paulo Coelho", "978-0062315007", "Fiction", 1988, 5),
        ("To Kill a Mockingbird", "Harper Lee", "978-0061935466", "Fiction", 1960, 4),
        ("Sapiens", "Yuval Noah Harari", "978-0062316097", "Non-Fiction", 2011, 3),
        ("Atomic Habits", "James Clear", "978-0735211292", "Self-Help", 2018, 4),
        ("The Great Gatsby", "F. Scott Fitzgerald", "978-0743273565", "Fiction", 1925, 3),
        ("Design Patterns", "Gang of Four", "978-0201633610", "Technology", 1994, 2),
        ("Introduction to Algorithms", "Cormen et al.", "978-0262046305", "Technology", 2022, 2),
    ]
    book_ids = []
    for args in books:
        b = lib.add_book(*args)
        book_ids.append(b.book_id)
        print(f"  Book: {b.title} → {b.book_id}")

    # ── Members ────────────────────────────────────────────────────────────────
    members_data = [
        ("Riya Sharma",   "riya@email.com",   "9876543210", "New Delhi",  "student"),
        ("Arjun Verma",   "arjun@email.com",  "9123456789", "Noida",      "premium"),
        ("Priya Singh",   "priya@email.com",  "9234567890", "Gurgaon",    "basic"),
        ("Rohan Gupta",   "rohan@email.com",  "9345678901", "Delhi",      "student"),
        ("Sneha Patel",   "sneha@email.com",  "9456789012", "Faridabad",  "basic"),
    ]
    member_ids = []
    for args in members_data:
        ok, msg, m = lib.register_member(*args)
        if m:
            member_ids.append(m.member_id)
            print(f"  Member: {m.name} → {m.member_id}")

    # ── Sample Transactions ────────────────────────────────────────────────────
    if len(member_ids) >= 3 and len(book_ids) >= 5:
        lib.borrow_book(member_ids[0], book_ids[0])   # Riya borrows Clean Code
        lib.borrow_book(member_ids[0], book_ids[2])   # Riya borrows Python Crash Course
        lib.borrow_book(member_ids[1], book_ids[4])   # Arjun borrows Hands-On ML
        lib.borrow_book(member_ids[2], book_ids[6])   # Priya borrows To Kill a Mockingbird
        print("  Sample borrow transactions created.")

    print("\nDemo data seeded successfully!")
    print("Run 'python main.py' to start the application.\n")


if __name__ == "__main__":
    seed()
