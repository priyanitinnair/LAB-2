import os
import matplotlib.pyplot as plt
import sqlite3
from datetime import datetime

# Add this function to fix the ImportError
def clear_screen():
    # For Windows
    if os.name == 'nt':
        _ = os.system('cls')
    # For Mac and Linux
    else:
        _ = os.system('clear')

def display_stock_chart(symbol):
    # Keep your existing chart code here...
    conn = sqlite3.connect("stocks.db")
    cur = conn.cursor()
    cur.execute("SELECT date, price FROM dailyData WHERE symbol=? ORDER BY date", (symbol,))
    rows = cur.fetchall()
    conn.close()

    if not rows:
        print(f"No data found for {symbol}")
        return

    dates = [datetime.strptime(r[0], "%Y-%m-%d") for r in rows]
    prices = [r[1] for r in rows]

    plt.figure(figsize=(10, 5))
    plt.plot(dates, prices, marker='o', label=symbol)
    plt.title(f"Price History: {symbol}")
    plt.xlabel("Date")
    plt.ylabel("Price ($)")
    plt.grid(True)
    plt.legend()
    plt.show()