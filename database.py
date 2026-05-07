import sqlite3

DB_NAME = "finance_tracker.db"

def connect():
    return sqlite3.connect(DB_NAME)

def create_tables():
    conn = connect()
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            income REAL DEFAULT 0
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Categories (
            category_id INTEGER PRIMARY KEY,
            category_name TEXT UNIQUE NOT NULL
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Transactions (
            transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            transaction_date TEXT,
            amount REAL,
            description TEXT,
            category_id INTEGER,
            FOREIGN KEY (user_id) REFERENCES Users(user_id),
            FOREIGN KEY (category_id) REFERENCES Categories(category_id)
        )
    ''')

    categories = [
        (1, "Food"), (2, "Transport"), (3, "Shopping"),
        (4, "Entertainment"), (5, "Education"), (6, "Miscellaneous")
    ]
    cursor.executemany("INSERT OR IGNORE INTO Categories VALUES (?, ?)", categories)

    conn.commit()
    conn.close()

def get_or_create_user(username):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT user_id FROM Users WHERE username = ?", (username,))
    user = cursor.fetchone()
    if user:
        conn.close()
        return user[0], False
    else:
        cursor.execute("INSERT INTO Users (username) VALUES (?)", (username,))
        conn.commit()
        user_id = cursor.lastrowid
        conn.close()
        return user_id, True

def get_all_users():
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT username FROM Users ORDER BY username")
    users = [row[0] for row in cursor.fetchall()]
    conn.close()
    return users

def insert_transaction(user_id, date, amount, description, category_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO Transactions (user_id, transaction_date, amount, description, category_id)
        VALUES (?, ?, ?, ?, ?)
    ''', (user_id, date, amount, description, category_id))
    conn.commit()
    conn.close()

def get_category_totals(user_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT c.category_name, ROUND(SUM(t.amount), 2)
        FROM Transactions t
        JOIN Categories c ON t.category_id = c.category_id
        WHERE t.user_id = ?
        GROUP BY c.category_name
        ORDER BY SUM(t.amount) DESC
    ''', (user_id,))
    data = cursor.fetchall()
    conn.close()
    return data

def get_monthly_totals(user_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT strftime('%Y-%m', transaction_date) as month, ROUND(SUM(amount), 2)
        FROM Transactions
        WHERE user_id = ?
        GROUP BY month
        ORDER BY month
    ''', (user_id,))
    data = cursor.fetchall()
    conn.close()
    return data

def get_monthly_category_breakdown(user_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT strftime('%Y-%m', t.transaction_date) as month,
               c.category_name, ROUND(SUM(t.amount), 2)
        FROM Transactions t
        JOIN Categories c ON t.category_id = c.category_id
        WHERE t.user_id = ?
        GROUP BY month, c.category_name
        ORDER BY month
    ''', (user_id,))
    data = cursor.fetchall()
    conn.close()
    return data

def get_all_transactions(user_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT t.transaction_date, t.description, t.amount, c.category_name
        FROM Transactions t
        JOIN Categories c ON t.category_id = c.category_id
        WHERE t.user_id = ?
        ORDER BY t.transaction_date DESC
    ''', (user_id,))
    data = cursor.fetchall()
    conn.close()
    return data

def get_top_transactions(user_id, limit=5):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT t.transaction_date, t.description, t.amount, c.category_name
        FROM Transactions t
        JOIN Categories c ON t.category_id = c.category_id
        WHERE t.user_id = ?
        ORDER BY t.amount DESC
        LIMIT ?
    ''', (user_id, limit))
    data = cursor.fetchall()
    conn.close()
    return data

def get_total_spending(user_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT ROUND(SUM(amount), 2) FROM Transactions WHERE user_id = ?", (user_id,))
    total = cursor.fetchone()[0]
    conn.close()
    return total or 0

def get_weekly_totals(user_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT strftime('%W', transaction_date) as week,
               strftime('%Y', transaction_date) as year,
               ROUND(SUM(amount), 2)
        FROM Transactions
        WHERE user_id = ?
        GROUP BY year, week
        ORDER BY year, week
    ''', (user_id,))
    data = cursor.fetchall()
    conn.close()
    return data

def get_day_of_week_totals(user_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT strftime('%w', transaction_date) as dow, ROUND(SUM(amount), 2)
        FROM Transactions
        WHERE user_id = ?
        GROUP BY dow
        ORDER BY dow
    ''', (user_id,))
    data = cursor.fetchall()
    conn.close()
    return data

def get_user_income(user_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT income FROM Users WHERE user_id = ?", (user_id,))
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else 0

def set_user_income(user_id, income):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("UPDATE Users SET income = ? WHERE user_id = ?", (income, user_id))
    conn.commit()
    conn.close()

def get_full_summary(user_id):
    """Returns a complete financial summary dict for the AI chatbot context."""
    category_totals = get_category_totals(user_id)
    monthly_totals = get_monthly_totals(user_id)
    top_txns = get_top_transactions(user_id, 5)
    total = get_total_spending(user_id)
    income = get_user_income(user_id)

    summary = {
        "total_spending": total,
        "income": income,
        "savings": round(income - total, 2) if income > 0 else "Not set",
        "category_breakdown": {cat: amt for cat, amt in category_totals},
        "monthly_totals": {month: amt for month, amt in monthly_totals},
        "top_5_transactions": [
            {"date": d, "description": desc, "amount": amt, "category": cat}
            for d, desc, amt, cat in top_txns
        ]
    }
    return summary
