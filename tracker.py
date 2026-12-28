import csv
from datetime import datetime
from pathlib import Path
import database

REPORT_PATH = Path("monthly_report.csv")


def add_expense():
    description = input("\nPlease enter the description: ").strip().lower()
    if not description:
        print("Description can not be blank.")
        return

    category = input("Please enter the category: ").strip().lower()
    if not category:
        print("Category can not be empty.")
        return

    while True:
        try:
            amount = int(input("Please enter the amount in whole rupees: "))

            if amount <= 0:
                print("Amount must be greater than zero.")
                continue

            break

        except ValueError:
            print("Please enter a whole number.")

    while True:
        expense_date = input("Please enter the date (YYYY-MM-DD): ").strip()

        try:
            datetime.strptime(expense_date, "%Y-%m-%d")
            break

        except ValueError:
            print("Please enter a valid date in YYYY-MM-DD format.")

    expense = {
        "description": description,
        "category": category,
        "amount": amount,
        "date": expense_date
    }

    if database.add_expense(expense):
        print("\nExpense added successfully!")


def list_expenses():
    print('''
    ===============================================
                    View All Expenses
    ===============================================
    ''')

    expenses = database.list_expenses()

    if not expenses:
        print("No expenses recorded yet.")
        return

    for expense in expenses:
        print(
            f"Expense Id: {expense['expense_id']}, "
            f"Description: {expense['description']}, "
            f"Category: {expense['category']}, "
            f"Amount: Rs. {expense['amount']}, "
            f"Date: {expense['date']}"
        )


def calculate_total():
    return database.calculate_total()


def search_expenses_by_cat():
    category = input("Please enter the category: ").strip().lower()

    if not category:
        print("Category can not be empty.")
        return

    expenses = database.list_expenses()

    print(f'''
    ===============================================================
                    Expenses in {category} category
    ===============================================================
    ''')

    found = False
    filtered_total = 0

    for expense in expenses:
        if expense["category"].lower() == category:
            print(
                f"Expense Id: {expense['expense_id']}, "
                f"Description: {expense['description']}, "
                f"Category: {expense['category']}, "
                f"Amount: Rs. {expense['amount']}"
            )

            filtered_total += expense["amount"]
            found = True

    if found:
        print(f"\nTotal spent in {category}: Rs. {filtered_total}")
    else:
        print(f"No expenses found in {category} category.")


def delete_expense():
    try:
        expense_id = int(input("Enter expense_id for deletion: "))

        if database.delete_expense(expense_id):
            print("\nExpense deleted successfully.")
        else:
            print("\nExpense wasn't found.")

    except ValueError:
        print("\nPlease enter a valid expense id.")


def monthly_report():
    while True:
        month = input(
            "\nPlease enter the month (YYYY-MM): "
        ).strip()

        try:
            datetime.strptime(month, "%Y-%m")
            break

        except ValueError:
            print("Please enter a valid month in YYYY-MM format.")

    expenses = database.list_expenses()

    selected_expenses = [
        expense for expense in expenses
        if expense["date"].startswith(month)
    ]

    print(f'''
    ===============================================================
                    Monthly Report: {month}
    ===============================================================
    ''')

    if not selected_expenses:
        print(f"No expenses found for {month}.")
        print("Try selecting another month.")
        return

    category_totals = database.monthly_category_totals(month)
    monthly_total = database.calculate_total(month=month)

    for expense in category_totals:
        print(
            f"Category: {expense['category']}, "
            f"Total: Rs. {expense['total']}"
        )

    print(f"\nMonthly Total: Rs. {monthly_total}")

    try:
        with REPORT_PATH.open("w", newline="") as file:
            writer = csv.writer(file)

            writer.writerow(["Month", month])
            writer.writerow(["Category", "Total Amount"])

            for expense in category_totals:
                writer.writerow([
                    expense["category"],
                    expense["total"]
                ])

            writer.writerow(["Grand Total", monthly_total])

        print(f"\nMonthly report exported to {REPORT_PATH}.")

    except OSError:
        print("\nUnable to export monthly report.")


def main():
    database.initialize_database(migrate=True)

    expenses = database.list_expenses()
    print(f"\nLoaded {len(expenses)} saved expense(s).")

    while True:
        try:
            choice = int(input('''
                    ===============================================
                                    Expense Tracker
                    ===============================================

                    1. Add Expense
                    2. Show Total
                    3. View All Expense
                    4. Filter Expense By Category
                    5. Remove Expense
                    6. Monthly Report
                    0. Exit

                    Enter your choice: '''))

        except ValueError:
            print("Please enter a valid menu number.")
            continue

        if choice == 1:
            add_expense()
        elif choice == 2:
            print(f"\nTotal Amount Spent: Rs. {calculate_total()}")
        elif choice == 3:
            list_expenses()
        elif choice == 4:
            search_expenses_by_cat()
        elif choice == 5:
            delete_expense()
        elif choice == 6:
            monthly_report()
        elif choice == 0:
            print("Thank you for using Expense Tracker!")
            break
        else:
            print("\nInvalid choice. Please try again.")


if __name__ == "__main__":
    main()