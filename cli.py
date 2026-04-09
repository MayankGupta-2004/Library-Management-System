"""
cli.py — Interactive command-line interface for the Library Management System
"""

import sys
from typing import Optional

import library as lib


# ─── Display Helpers ──────────────────────────────────────────────────────────

RESET  = "\033[0m"
BOLD   = "\033[1m"
GREEN  = "\033[92m"
RED    = "\033[91m"
YELLOW = "\033[93m"
CYAN   = "\033[96m"
BLUE   = "\033[94m"


def c(text, color):
    return f"{color}{text}{RESET}"


def header(title: str):
    width = 56
    print()
    print(c("=" * width, CYAN))
    print(c(f"  {title.upper()}", BOLD + CYAN))
    print(c("=" * width, CYAN))


def success(msg: str):
    print(c(f"  ✓  {msg}", GREEN))


def error(msg: str):
    print(c(f"  ✗  {msg}", RED))


def info(msg: str):
    print(c(f"  ℹ  {msg}", YELLOW))


def divider():
    print(c("  " + "-" * 52, CYAN))


def prompt(text: str, default: str = "") -> str:
    suffix = f" [{default}]" if default else ""
    val = input(c(f"  → {text}{suffix}: ", BOLD)).strip()
    return val if val else default


def prompt_int(text: str, default: int = 0) -> int:
    while True:
        raw = prompt(text, str(default))
        try:
            return int(raw)
        except ValueError:
            error("Please enter a whole number.")


def prompt_float(text: str, default: float = 0.0) -> float:
    while True:
        raw = prompt(text, str(default))
        try:
            return float(raw)
        except ValueError:
            error("Please enter a number.")


def menu(title: str, options: list) -> str:
    print()
    print(c(f"  {title}", BOLD))
    divider()
    for key, label in options:
        print(f"    {c(key, BOLD + CYAN)}  {label}")
    divider()
    return prompt("Choice").upper()


def pause():
    input(c("\n  Press Enter to continue...", YELLOW))


# ─── Book Screens ─────────────────────────────────────────────────────────────

def screen_add_book():
    header("Add / Register Book")
    title  = prompt("Title")
    author = prompt("Author")
    isbn   = prompt("ISBN")
    genre  = prompt("Genre", "General")
    year   = prompt_int("Year", 2024)
    copies = prompt_int("Number of copies", 1)

    if not title or not author or not isbn:
        error("Title, Author, and ISBN are required.")
        return

    book = lib.add_book(title, author, isbn, genre, year, copies)
    success(f"Book registered: {book}")


def screen_search_books():
    header("Search Books")
    query  = prompt("Search (title / author / ISBN, or leave blank for all)")
    genre  = prompt("Filter by genre (leave blank for all)")
    avail  = prompt("Show available only? (y/n)", "n").lower() == "y"

    results = lib.search_books(query, genre, avail)
    if not results:
        info("No books found.")
        return

    print()
    print(c(f"  Found {len(results)} book(s):\n", BOLD))
    for book in results:
        status_color = GREEN if book.available_copies > 0 else RED
        print(f"    {c(book.book_id, CYAN)}  {book.title}")
        print(f"          by {book.author}  |  Genre: {book.genre}  |  Year: {book.year}")
        print(f"          Copies: {c(str(book.available_copies), status_color)}/{book.total_copies} available")
        print()


def screen_remove_book():
    header("Remove Book")
    book_id = prompt("Book ID to remove").upper()
    ok, msg = lib.remove_book(book_id)
    (success if ok else error)(msg)


# ─── Member Screens ───────────────────────────────────────────────────────────

def screen_register_member():
    header("Register New Member")
    name    = prompt("Full Name")
    email   = prompt("Email")
    phone   = prompt("Phone")
    address = prompt("Address")
    print(c("  Membership types: basic (3 books) | student (5) | premium (7)", YELLOW))
    mtype   = prompt("Membership type", "basic").lower()

    if not name or not email:
        error("Name and Email are required.")
        return

    ok, msg, member = lib.register_member(name, email, phone, address, mtype)
    (success if ok else error)(msg)
    if member:
        info(f"Member ID: {member.member_id}")


def screen_search_members():
    header("Search Members")
    query = prompt("Search by name / email / ID (or blank for all)")
    results = lib.search_members(query)
    if not results:
        info("No members found.")
        return
    print()
    for m in results:
        status_color = GREEN if m.status.value == "active" else RED
        print(f"    {c(m.member_id, CYAN)}  {m.name}  |  {m.email}")
        print(f"          {m.membership_type.capitalize()} membership  |  "
              f"Status: {c(m.status.value, status_color)}  |  "
              f"Books: {len(m.books_borrowed)}/{m.borrow_limit}  |  "
              f"Fine: ₹{m.fine_due:.2f}")
        print()


def screen_member_detail():
    header("Member Detail")
    member_id = prompt("Member ID").upper()
    member = lib.get_member(member_id)
    if not member:
        error(f"Member '{member_id}' not found.")
        return

    print()
    print(c(f"  {member.name}", BOLD))
    print(f"  ID         : {member.member_id}")
    print(f"  Email      : {member.email}")
    print(f"  Phone      : {member.phone}")
    print(f"  Address    : {member.address}")
    print(f"  Membership : {member.membership_type.capitalize()}")
    print(f"  Status     : {c(member.status.value, GREEN if member.status.value=='active' else RED)}")
    print(f"  Joined     : {member.joined_on}")
    print(f"  Fine Due   : ₹{member.fine_due:.2f}")

    if member.books_borrowed:
        print(c("\n  Currently borrowed:", BOLD))
        for bid in member.books_borrowed:
            book = lib.get_book(bid)
            print(f"    • {bid}  {book.title if book else '(unknown)'}")


# ─── Transaction Screens ──────────────────────────────────────────────────────

def screen_borrow():
    header("Issue Book to Member")
    member_id = prompt("Member ID").upper()
    book_id   = prompt("Book ID").upper()
    ok, msg   = lib.borrow_book(member_id, book_id)
    (success if ok else error)(msg)


def screen_return():
    header("Return Book")
    member_id = prompt("Member ID").upper()
    book_id   = prompt("Book ID").upper()
    ok, msg   = lib.return_book(member_id, book_id)
    (success if ok else error)(msg)


def screen_reserve():
    header("Reserve Book")
    member_id = prompt("Member ID").upper()
    book_id   = prompt("Book ID").upper()
    ok, msg   = lib.reserve_book(member_id, book_id)
    (success if ok else error)(msg)


def screen_pay_fine():
    header("Collect Fine Payment")
    member_id = prompt("Member ID").upper()
    member = lib.get_member(member_id)
    if not member:
        error(f"Member '{member_id}' not found.")
        return
    info(f"Outstanding fine for {member.name}: ₹{member.fine_due:.2f}")
    amount = prompt_float("Amount to pay")
    ok, msg = lib.pay_fine(member_id, amount)
    (success if ok else error)(msg)


# ─── Report Screens ───────────────────────────────────────────────────────────

def screen_inventory_report():
    header("Inventory Report")
    r = lib.report_inventory()
    print()
    print(f"  Total titles    : {c(str(r['total_titles']), BOLD)}")
    print(f"  Total copies    : {r['total_copies']}")
    print(f"  Available       : {c(str(r['available_copies']), GREEN)}")
    print(f"  Currently out   : {c(str(r['borrowed_copies']), YELLOW)}")
    if r["genres"]:
        print(c("\n  Books by genre:", BOLD))
        for genre, count in sorted(r["genres"].items(), key=lambda x: -x[1]):
            print(f"    {genre:<20} {count} title(s)")


def screen_overdue_report():
    header("Overdue Books Report")
    overdue = lib.report_overdue()
    if not overdue:
        success("No overdue books — all clear!")
        return
    print(c(f"\n  {len(overdue)} overdue item(s):\n", BOLD + RED))
    for item in overdue:
        print(f"    {c(item['transaction_id'], CYAN)}")
        print(f"      Member  : {item['member_name']}  ({item['member_id']})")
        print(f"      Book    : {item['book_title']}  ({item['book_id']})")
        print(f"      Due     : {item['due_date']}  |  "
              f"{c(str(item['days_overdue']) + ' days overdue', RED)}  |  "
              f"Fine: ₹{item['estimated_fine']:.2f}")
        print()


def screen_popular_books():
    header("Most Borrowed Books")
    top = lib.report_popular_books(10)
    if not top:
        info("No borrowing data yet.")
        return
    print()
    for i, item in enumerate(top, 1):
        print(f"  {c(str(i).rjust(2), BOLD)}. {item['title']}")
        print(f"       by {item['author']}  |  Borrowed {c(str(item['times_borrowed']), CYAN)} time(s)")
        print()


def screen_member_history():
    header("Member Borrowing History")
    member_id = prompt("Member ID").upper()
    member = lib.get_member(member_id)
    if not member:
        error(f"Member '{member_id}' not found.")
        return

    history = lib.report_member_history(member_id)
    if not history:
        info("No transactions found for this member.")
        return

    print(c(f"\n  History for {member.name} ({member_id}):\n", BOLD))
    for txn in reversed(history):
        book = lib.get_book(txn.book_id)
        type_color = GREEN if txn.transaction_type.value == "return" else BLUE
        print(f"  {c(txn.transaction_id, CYAN)}  "
              f"{c(txn.transaction_type.value.upper(), type_color)}")
        print(f"    Book    : {book.title if book else txn.book_id}")
        print(f"    Date    : {txn.transaction_date}")
        if txn.due_date:
            print(f"    Due     : {txn.due_date}")
        if txn.fine_amount:
            print(f"    Fine    : ₹{txn.fine_amount:.2f}")
        print()


# ─── Main Menu ────────────────────────────────────────────────────────────────

def main():
    print()
    print(c("  ╔══════════════════════════════════════════╗", CYAN + BOLD))
    print(c("  ║       LIBRARY MANAGEMENT SYSTEM         ║", CYAN + BOLD))
    print(c("  ║          Python Edition v1.0            ║", CYAN))
    print(c("  ╚══════════════════════════════════════════╝", CYAN + BOLD))

    while True:
        choice = menu("Main Menu", [
            ("1", "Book Management"),
            ("2", "Member Management"),
            ("3", "Transactions  (Borrow / Return / Reserve)"),
            ("4", "Reports"),
            ("Q", "Quit"),
        ])

        if choice == "1":
            book_menu()
        elif choice == "2":
            member_menu()
        elif choice == "3":
            transaction_menu()
        elif choice == "4":
            reports_menu()
        elif choice == "Q":
            print(c("\n  Goodbye!\n", GREEN + BOLD))
            sys.exit(0)
        else:
            error("Invalid choice. Please try again.")


def book_menu():
    while True:
        choice = menu("Book Management", [
            ("1", "Add / Register a book"),
            ("2", "Search books"),
            ("3", "Remove a book"),
            ("B", "Back to main menu"),
        ])
        if choice == "1":
            screen_add_book()
            pause()
        elif choice == "2":
            screen_search_books()
            pause()
        elif choice == "3":
            screen_remove_book()
            pause()
        elif choice == "B":
            return
        else:
            error("Invalid choice.")


def member_menu():
    while True:
        choice = menu("Member Management", [
            ("1", "Register new member"),
            ("2", "Search members"),
            ("3", "View member details"),
            ("4", "Collect fine payment"),
            ("B", "Back to main menu"),
        ])
        if choice == "1":
            screen_register_member()
            pause()
        elif choice == "2":
            screen_search_members()
            pause()
        elif choice == "3":
            screen_member_detail()
            pause()
        elif choice == "4":
            screen_pay_fine()
            pause()
        elif choice == "B":
            return
        else:
            error("Invalid choice.")


def transaction_menu():
    while True:
        choice = menu("Transactions", [
            ("1", "Issue book  (borrow)"),
            ("2", "Return book"),
            ("3", "Reserve book"),
            ("B", "Back to main menu"),
        ])
        if choice == "1":
            screen_borrow()
            pause()
        elif choice == "2":
            screen_return()
            pause()
        elif choice == "3":
            screen_reserve()
            pause()
        elif choice == "B":
            return
        else:
            error("Invalid choice.")


def reports_menu():
    while True:
        choice = menu("Reports", [
            ("1", "Inventory summary"),
            ("2", "Overdue books"),
            ("3", "Most popular books"),
            ("4", "Member borrowing history"),
            ("B", "Back to main menu"),
        ])
        if choice == "1":
            screen_inventory_report()
            pause()
        elif choice == "2":
            screen_overdue_report()
            pause()
        elif choice == "3":
            screen_popular_books()
            pause()
        elif choice == "4":
            screen_member_history()
            pause()
        elif choice == "B":
            return
        else:
            error("Invalid choice.")


if __name__ == "__main__":
    main()
