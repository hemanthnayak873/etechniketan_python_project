"""
Personal Expense Tracker (Console-Based Application)
------------------------------------------------------
A menu-driven CLI application for managing personal expenses.

Features:
  1. Add a New Expense
  2. View All Expenses (tabular)
  3. Search for an Expense
  4. Update an Existing Expense
  5. Delete an Expense
  6. View Total Expense Summary (bonus: category breakdown + grand total)
  7. Exit & Save

Design:
  - Expense: data model for a single transaction.
  - ExpenseTracker: manager class holding the in-memory collection and
    controlling all CRUD + persistence logic.

Persistence:
  - Data is stored in a CSV file (expenses.csv) in the same directory.
"""

import csv
import os
from datetime import datetime

DATA_FILE = "expenses.csv"
DATE_FORMAT = "%d-%m-%Y"


class Expense:
    """Blueprint for a single expense transaction."""

    def __init__(self, expense_id, title, amount, category, date):
        self.id = expense_id
        self.title = title
        self.amount = amount
        self.category = category
        self.date = date

    def to_row(self):
        """Convert this Expense into a list suitable for CSV writing."""
        return [self.id, self.title, f"{self.amount:.2f}", self.category, self.date]

    @staticmethod
    def from_row(row):
        """Reconstruct an Expense object from a CSV row."""
        expense_id, title, amount, category, date = row
        return Expense(int(expense_id), title, float(amount), category, date)


class ExpenseTracker:
    """Manager class: holds the collection of expenses and controls CRUD logic."""

    def __init__(self, data_file=DATA_FILE):
        self.data_file = data_file
        self.expenses = []
        self.next_id = 1
        self.load_from_disk()

    # ---------------------------------------------------------------
    # Persistence
    # ---------------------------------------------------------------
    def load_from_disk(self):
        """Load existing records from the CSV file, if present."""
        if not os.path.exists(self.data_file):
            return
        try:
            with open(self.data_file, "r", newline="", encoding="utf-8") as f:
                reader = csv.reader(f)
                next(reader, None)  # skip header row
                for row in reader:
                    if not row:
                        continue
                    try:
                        expense = Expense.from_row(row)
                        self.expenses.append(expense)
                    except (ValueError, TypeError):
                        # Skip corrupted rows rather than crashing on startup
                        continue
            if self.expenses:
                self.next_id = max(e.id for e in self.expenses) + 1
        except OSError as err:
            print(f"--> [WARNING]: Could not read data file ({err}). Starting fresh.")

    def save_to_disk(self):
        """Write the full in-memory collection back to the CSV file."""
        try:
            with open(self.data_file, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["ID", "Title", "Amount", "Category", "Date"])
                for expense in self.expenses:
                    writer.writerow(expense.to_row())
            print(f"--> [SYSTEM]: All records safely serialized to '{self.data_file}'.")
        except OSError as err:
            print(f"--> [ERROR]: Failed to save data ({err}).")

    # ---------------------------------------------------------------
    # ID generation
    # ---------------------------------------------------------------
    def generate_id(self):
        """Generate a guaranteed-unique auto-incrementing transactional ID."""
        new_id = self.next_id
        self.next_id += 1
        return new_id

    # ---------------------------------------------------------------
    # CRUD operations
    # ---------------------------------------------------------------
    def add_expense(self, title, amount, category, date):
        expense_id = self.generate_id()
        expense = Expense(expense_id, title, amount, category, date)
        self.expenses.append(expense)
        return expense

    def find_expense(self, expense_id):
        for expense in self.expenses:
            if expense.id == expense_id:
                return expense
        return None

    def update_expense(self, expense_id, title=None, amount=None, category=None, date=None):
        expense = self.find_expense(expense_id)
        if expense is None:
            return None
        if title:
            expense.title = title
        if amount is not None:
            expense.amount = amount
        if category:
            expense.category = category
        if date:
            expense.date = date
        return expense

    def delete_expense(self, expense_id):
        expense = self.find_expense(expense_id)
        if expense is None:
            return False
        self.expenses.remove(expense)
        return True

    # ---------------------------------------------------------------
    # Reporting
    # ---------------------------------------------------------------
    def grand_total(self):
        return sum(e.amount for e in self.expenses)

    def category_breakdown(self):
        breakdown = {}
        for expense in self.expenses:
            breakdown[expense.category] = breakdown.get(expense.category, 0) + expense.amount
        return breakdown


# =====================================================================
# Input validation helpers
# =====================================================================

def prompt_amount():
    """Repeatedly prompt until a valid numerical decimal amount is entered."""
    while True:
        raw = input("Enter Expense Amount: ").strip()
        try:
            amount = float(raw)
            if amount < 0:
                print("--> [ERROR]: Amount cannot be negative. Please try again.")
                continue
            return amount
        except ValueError:
            print("--> [ERROR]: Invalid monetary value. Please enter a valid numerical decimal amount.")


def prompt_date():
    """
    Prompt for a date in strict DD-MM-YYYY format.
    Blank input auto-fills with the current system date.
    """
    while True:
        raw = input("Enter Expense Date (DD-MM-YYYY) or leave blank for today: ").strip()
        if raw == "":
            today = datetime.now().strftime(DATE_FORMAT)
            print(f"--> [SYSTEM]: Blank detected. Auto-assigned current timestamp date: {today}")
            return today
        try:
            parsed = datetime.strptime(raw, DATE_FORMAT)
            # Re-format to guarantee exact DD-MM-YYYY (e.g. zero-padded) output
            return parsed.strftime(DATE_FORMAT)
        except ValueError:
            print("--> [ERROR]: Invalid date format. Dates must strictly match DD-MM-YYYY.")


def prompt_id(action_label="ID"):
    """Repeatedly prompt until a valid integer ID is entered."""
    while True:
        raw = input(f"Enter Expense {action_label}: ").strip()
        try:
            return int(raw)
        except ValueError:
            print("--> [ERROR]: Invalid ID. Please enter a whole number.")


def prompt_nonempty(label):
    """Prompt until a non-empty string is entered."""
    while True:
        raw = input(f"Enter Expense {label}: ").strip()
        if raw:
            return raw
        print(f"--> [ERROR]: {label} cannot be empty. Please try again.")


# =====================================================================
# Menu actions
# =====================================================================

def action_add(tracker):
    print()
    title = prompt_nonempty("Title")
    amount = prompt_amount()
    category = prompt_nonempty("Category")
    date = prompt_date()
    expense = tracker.add_expense(title, amount, category, date)
    print(f"\nSuccess: New record securely appended! [Generated ID: {expense.id}]\n")


def action_view_all(tracker):
    print()
    if not tracker.expenses:
        print("--> [INFO]: No expense records found.\n")
        return
    header = f"{'ID':<6}{'Title':<25}{'Amount':>12}  {'Category':<15}{'Date':<12}"
    print(header)
    print("-" * len(header))
    for e in tracker.expenses:
        print(f"{e.id:<6}{e.title:<25}{e.amount:>12,.2f}  {e.category:<15}{e.date:<12}")
    print()


def action_search(tracker):
    print()
    expense_id = prompt_id("ID to search")
    expense = tracker.find_expense(expense_id)
    if expense is None:
        print(f"--> [ERROR]: No expense found with ID {expense_id}.\n")
        return
    print("\n--- RECORD FOUND ---")
    print(f"ID       : {expense.id}")
    print(f"Title    : {expense.title}")
    print(f"Amount   : {expense.amount:,.2f}")
    print(f"Category : {expense.category}")
    print(f"Date     : {expense.date}\n")


def action_update(tracker):
    print()
    expense_id = prompt_id("ID to update")
    expense = tracker.find_expense(expense_id)
    if expense is None:
        print(f"--> [ERROR]: No expense found with ID {expense_id}.\n")
        return

    print("--> Leave a field blank to keep its current value.")
    new_title = input(f"Enter new Title [{expense.title}]: ").strip()

    while True:
        raw_amount = input(f"Enter new Amount [{expense.amount:.2f}]: ").strip()
        if raw_amount == "":
            new_amount = None
            break
        try:
            new_amount = float(raw_amount)
            break
        except ValueError:
            print("--> [ERROR]: Invalid monetary value. Please enter a valid numerical decimal amount.")

    new_category = input(f"Enter new Category [{expense.category}]: ").strip()

    raw_date = input(f"Enter new Date DD-MM-YYYY [{expense.date}]: ").strip()
    new_date = None
    if raw_date:
        try:
            new_date = datetime.strptime(raw_date, DATE_FORMAT).strftime(DATE_FORMAT)
        except ValueError:
            print("--> [ERROR]: Invalid date format. Keeping original date.")

    tracker.update_expense(
        expense_id,
        title=new_title if new_title else None,
        amount=new_amount,
        category=new_category if new_category else None,
        date=new_date,
    )
    print(f"\nSuccess: Record {expense_id} updated dynamically in memory.\n")


def action_delete(tracker):
    print()
    expense_id = prompt_id("ID to delete")
    confirm = input(f"Are you sure you want to delete record {expense_id}? (y/n): ").strip().lower()
    if confirm != "y":
        print("--> [SYSTEM]: Deletion cancelled.\n")
        return
    if tracker.delete_expense(expense_id):
        print(f"\nSuccess: Record {expense_id} safely removed from the tracking ledger.\n")
    else:
        print(f"--> [ERROR]: No expense found with ID {expense_id}.\n")


def action_summary(tracker):
    print()
    print("=" * 20 + " FINANCIAL TELEMETRY DASHBOARD " + "=" * 20)
    print()
    print("--- COMPREHENSIVE STATUS SUMMARY ---")
    print(f"Grand Combined Total Expenditures : Rs.{tracker.grand_total():,.2f}")
    print(f"Total Active Unique Tracked Items  : {len(tracker.expenses)} Records")
    print()
    print("--- DYNAMIC CATEGORY-WISE BREAKDOWN ---")
    breakdown = tracker.category_breakdown()
    if not breakdown:
        print("(no records yet)")
    else:
        for category, total in sorted(breakdown.items()):
            print(f"{category:<15}: Rs.{total:,.2f}")
    print()
    print("=" * 72)
    print()


# =====================================================================
# Main menu loop
# =====================================================================

def print_menu():
    print("=== PERSONAL EXPENSE TRACKER ===")
    print("1. Add New Expense")
    print("2. View All Expenses")
    print("3. Search Expense")
    print("4. Update Expense")
    print("5. Delete Expense")
    print("6. View Summary Metrics")
    print("7. Exit & Save Data")


def main():
    tracker = ExpenseTracker()

    actions = {
        "1": action_add,
        "2": action_view_all,
        "3": action_search,
        "4": action_update,
        "5": action_delete,
        "6": action_summary,
    }

    while True:
        print_menu()
        choice = input("Choose option (1-7): ").strip()

        if choice == "7":
            tracker.save_to_disk()
            print("Goodbye! All data has been written to disk.")
            break

        action = actions.get(choice)
        if action is None:
            print("--> [ERROR]: Invalid option. Please choose a number between 1 and 7.\n")
            continue

        action(tracker)


if __name__ == "__main__":
    main()