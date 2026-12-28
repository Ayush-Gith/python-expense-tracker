# Python Expense Tracker

A command-line Expense Tracker built using Python.

## Features

- Add and delete expenses
- View all expenses
- Filter expenses by category
- Calculate total spending
- Generate monthly spending reports
- Export reports to CSV
- Store expenses in SQLite
- REST API using Flask
- Automated testing using pytest

## Requirements

- Python 3
- Flask
- pytest

## Installation

Create a virtual environment:

python -m venv .venv

Activate it on Windows:

.venv\Scripts\activate

Activate it on Linux or macOS:

source .venv/bin/activate

Install dependencies:

pip install -r requirements.txt

## Run Expense Tracker

python tracker.py

## Run Flask API

python app.py

## API Endpoints

GET /expenses

POST /expenses

DELETE /expenses/<id>

## Run Tests

python -m pytest
