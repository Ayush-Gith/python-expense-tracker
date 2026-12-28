from flask import Flask, request, jsonify
from datetime import datetime
from pathlib import Path
import database


def create_app(database_path=None):
    app = Flask(__name__)

    if database_path is None:
        database_path = Path("expenses.db")

    app.config["DATABASE"] = database_path

    database.initialize_database(database_path)

    @app.route("/expenses", methods=["GET"])
    def get_expenses():
        expenses = database.list_expenses(app.config["DATABASE"])
        return jsonify(expenses), 200

    @app.route("/expenses", methods=["POST"])
    def post_expense():
        expense = request.get_json(silent=True)

        if not isinstance(expense, dict):
            return jsonify({"error": "Please provide valid JSON data."}), 400

        description = expense.get("description")
        category = expense.get("category")
        amount = expense.get("amount")
        expense_date = expense.get("date")

        if not isinstance(description, str) or not description.strip():
            return jsonify({"error": "Description can not be blank."}), 400

        if not isinstance(category, str) or not category.strip():
            return jsonify({"error": "Category can not be blank."}), 400

        if type(amount) is not int or amount <= 0:
            return jsonify({"error": "Amount must be greater than zero."}), 400

        if not isinstance(expense_date, str):
            return jsonify({"error": "Date is required."}), 400

        try:
            datetime.strptime(expense_date, "%Y-%m-%d")
        except ValueError:
            return jsonify({"error": "Invalid date format. Use YYYY-MM-DD."}), 400

        new_expense = {
            "description": description.strip().lower(),
            "category": category.strip().lower(),
            "amount": amount,
            "date": expense_date
        }

        if database.add_expense(new_expense, app.config["DATABASE"]):
            return jsonify({
                "message": "Expense added successfully.",
                "expense": new_expense
            }), 201

        return jsonify({"error": "Unable to save expense."}), 500

    @app.route("/expenses/<int:expense_id>", methods=["DELETE"])
    def remove_expense(expense_id):
        if database.delete_expense(
            expense_id,
            app.config["DATABASE"]
        ):
            return jsonify({
                "message": "Expense deleted successfully."
            }), 200

        return jsonify({"error": "Expense wasn't found."}), 404

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)