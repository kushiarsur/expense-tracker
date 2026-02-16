from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import requests

app = Flask(__name__)
CORS(app)

# -------------------------
# Database helper
# -------------------------
def get_db():
    return sqlite3.connect("expenses.db")

# -------------------------
# Create table if not exists
# -------------------------
with get_db() as db:
    db.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            amount REAL
        )
    """)

# -------------------------
# GET all expenses
# -------------------------
@app.route("/expenses", methods=["GET"])
def get_expenses():
    db = get_db()
    rows = db.execute("SELECT title, amount FROM expenses").fetchall()

    expenses = []
    for r in rows:
        expenses.append({
            "title": r[0],
            "amount": r[1]
        })

    return jsonify(expenses)

# -------------------------
# POST new expense
# Uses EXTERNAL API (Currency conversion)
# -------------------------
@app.route("/expenses", methods=["POST"])
def add_expense():
    data = request.json
    print("Received data:", data)

    title = data.get("title")
    usd_amount = data.get("amount")

    # Default fallback
    inr_amount = usd_amount * 83  # approx conversion

    try:
        response = requests.get(
            "https://api.exchangerate.host/convert",
            params={
                "from": "USD",
                "to": "INR",
                "amount": usd_amount
            },
            timeout=5
        )

        api_data = response.json()
        print("External API response:", api_data)

        if "result" in api_data and api_data["result"] is not None:
            inr_amount = api_data["result"]

    except Exception as e:
        print("External API failed, using fallback:", e)

    # Save to DB
    db = get_db()
    db.execute(
        "INSERT INTO expenses (title, amount) VALUES (?, ?)",
        (title, inr_amount)
    )
    db.commit()

    return jsonify({
        "message": "Expense added successfully",
        "converted_amount": inr_amount
    })

# -------------------------
# Run server
# -------------------------
if __name__ == "__main__":
    app.run(port=5000)
