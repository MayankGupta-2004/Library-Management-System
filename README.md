# 📚 Library Management System

A fully-featured **command-line Library Management System** built in Python. Handles book inventory, member registration, borrow/return workflows, reservations, fine calculation, and reporting — all with a clean interactive CLI and JSON-based persistent storage.

---

## Features

| Area | Capabilities |
|------|-------------|
| **Books** | Add, search, update, remove books; duplicate ISBN detection; copy tracking |
| **Members** | Register members (Basic / Student / Premium); per-tier borrow limits; fine tracking |
| **Transactions** | Borrow, return, reserve books; due-date tracking; overdue fine calculation |
| **Fines** | Auto-calculated at ₹2/day overdue; fine payment collection; account suspension |
| **Reports** | Inventory summary, overdue report, popular books, member borrowing history |
| **Storage** | JSON file-based persistence — no database setup needed |

---

## Project Structure

```
library-management-system/
│
├── main.py                   # Entry point
├── cli.py                    # Interactive CLI interface (menus, prompts, display)
├── seed_data.py              # Populate demo books & members
├── requirements.txt
│
├── library/
│   ├── __init__.py           # Public API
│   ├── models.py             # Data models: Book, Member, Transaction
│   ├── database.py           # JSON persistence layer
│   └── library_service.py   # Business logic (borrow, return, fines, reports)
│
├── data/                     # Auto-generated JSON data files (gitignored)
│   ├── books.json
│   ├── members.json
│   └── transactions.json
│
└── tests/
    └── test_library.py       # Pytest test suite (30+ tests)
```

---

## Getting Started

### Prerequisites
- Python 3.8 or higher
- No external dependencies required to run (only `pytest` for tests)

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/MayankGupta-2004/Library-Management-System.git
cd Library-Management-System

# 2. (Optional) Create virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dev dependencies (for running tests)
pip install -r requirements.txt
```

### Run the Application

```bash
# Optional: seed with demo books and members first
python seed_data.py

# Start the application
python main.py
```

---

## Usage

The system uses a numbered menu interface:

```
╔══════════════════════════════════════════╗
║       LIBRARY MANAGEMENT SYSTEM         ║
║          Python Edition v1.0            ║
╚══════════════════════════════════════════╝

  Main Menu
  ─────────────────────────────────────────
    1  Book Management
    2  Member Management
    3  Transactions  (Borrow / Return / Reserve)
    4  Reports
    Q  Quit
```

### Example: Issue a book to a member
```
→ Main Menu: 3
→ Transactions: 1 (Issue book)
→ Member ID: MEM-AB12CD34
→ Book ID:   BK-XY98ZW12

  ✓  'Clean Code' issued to Riya Sharma.
     Due date: 2025-05-01. Transaction ID: TXN-FF3A9B21
```

---

## Membership Tiers

| Type | Borrow Limit |
|------|-------------|
| Basic | 3 books |
| Student | 5 books |
| Premium | 7 books |

---

## Fine Policy

- Books are due **14 days** after borrowing.
- Overdue fine: **₹2 per day**.
- Members with outstanding fines cannot borrow until the fine is paid.

---

## Running Tests

```bash
python -m pytest tests/ -v
```

Expected output:
```
tests/test_library.py::TestBooks::test_add_book                        PASSED
tests/test_library.py::TestBooks::test_add_book_duplicate_isbn_adds_copies  PASSED
tests/test_library.py::TestBooks::test_remove_book                     PASSED
...
30 passed in 0.42s
```

---

## Tech Stack

- **Language:** Python 3.8+
- **Architecture:** Layered (models → database → service → CLI)
- **Storage:** JSON files (no external database)
- **Testing:** pytest
- **CLI:** Standard library only (`os`, `sys`, `datetime`, `uuid`, `dataclasses`)

---

## Author

**Mayank Gupta**  
MCA Student @ Amity University, Noida  
AI/ML Engineer | Backend Developer | NLP Specialist  

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-blue?logo=linkedin)](https://linkedin.com/in/mayank-gupta-917768275)
[![GitHub](https://img.shields.io/badge/GitHub-Follow-black?logo=github)](https://github.com/MayankGupta-2004)

---

## License

This project is open source and available under the [MIT License](LICENSE).
