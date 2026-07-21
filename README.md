# Personal Expense Tracker (Console-Based Application)

A menu-driven Personal Expense Tracker built in Python 3. Manage daily
financial transactions entirely from the command line — add, view, search,
update, and delete expenses, with automatic CSV persistence between runs.

## Features

- **Add a New Expense** — record spending with auto-generated unique ID
- **View All Expenses** — clean tabular display of every record
- **Search for an Expense** — instant lookup by ID
- **Update an Existing Expense** — edit any field in memory (blank = keep current value)
- **Delete an Expense** — remove a record with confirmation prompt
- **View Summary Metrics** — live grand total + category-wise breakdown
- **Exit & Save** — writes all changes back to disk before quitting

### Bonus
- Category-wise spending breakdown dashboard
- Live grand total budget reporting

## Design

| Class | Responsibility |
|---|---|
| `Expense` | Data model for a single transaction (ID, title, amount, category, date) |
| `ExpenseTracker` | Manager class — holds the in-memory collection and handles all CRUD + persistence logic |

## Requirements

- Python 3.x (standard library only — no third-party packages needed)

## How to Run

```bash
python3 expense_tracker.py
```

On first run, a data file `expenses.csv` is created automatically in the
same directory as the script. On subsequent runs, existing records are
loaded back into memory before the menu appears.

## Usage

```
=== PERSONAL EXPENSE TRACKER ===
1. Add New Expense
2. View All Expenses
3. Search Expense
4. Update Expense
5. Delete Expense
6. View Summary Metrics
7. Exit & Save Data
Choose option (1-7):
```

- **Amount**: must be a valid decimal number (e.g. `42.50`). Invalid entries
  are rejected and re-prompted rather than crashing the program.
- **Date**: must strictly match `DD-MM-YYYY`. Leave blank to auto-fill
  today's date from the system clock.
- **ID**: auto-generated on add, guaranteed unique, resumes correctly from
  the highest existing ID after reloading saved data.

## Data Persistence

All expenses are stored in `expenses.csv` with the following columns:

```
ID,Title,Amount,Category,Date
```

Data is only written to disk on **Exit & Save Data** (option 7), keeping all
intermediate add/search/update/delete operations purely in memory until
final serialization, per the assignment's memory-management requirement.

## Project Structure

```
expense_tracker.py   # Full application (models, manager, CLI menu)
expenses.csv          # Generated automatically — persisted expense data
README.md             # This file
```

## Notes

- The sample spec uses the ₹ symbol for currency; this implementation uses
  `Rs.` instead to avoid Unicode rendering issues in some terminals. Swap it
  back to `₹` in `action_summary()` if your environment supports it.
