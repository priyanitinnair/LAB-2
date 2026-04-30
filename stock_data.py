import sqlite3
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import time
import csv
import os
from datetime import datetime
from stock_class import Stock, DailyData

def create_database():
    conn = sqlite3.connect("stocks.db")
    cur = conn.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS stocks (symbol TEXT PRIMARY KEY, name TEXT, shares REAL)")
    cur.execute("CREATE TABLE IF NOT EXISTS dailyData (symbol TEXT, date TEXT, price REAL, volume REAL, PRIMARY KEY (symbol, date))")
    conn.commit()
    conn.close()

def save_stock_data(stock_list):
    conn = sqlite3.connect("stocks.db")
    cur = conn.cursor()
    for stock in stock_list:
        cur.execute("INSERT OR REPLACE INTO stocks VALUES (?, ?, ?)", (stock.symbol, stock.name, stock.shares))
        for d in stock.DataList:
            cur.execute("INSERT OR REPLACE INTO dailyData VALUES (?, ?, ?, ?)", 
                        (stock.symbol, d.date.strftime("%Y-%m-%d"), d.close, d.volume))
    conn.commit()
    conn.close()

def load_stock_data(stock_list):
    stock_list.clear()
    if not os.path.exists("stocks.db"):
        create_database()
        return
    conn = sqlite3.connect("stocks.db")
    cur = conn.cursor()
    cur.execute("SELECT * FROM stocks")
    for row in cur.fetchall():
        s = Stock(row[0], row[1], row[2])
        cur.execute("SELECT date, price, volume FROM dailyData WHERE symbol=?", (s.symbol,))
        for d in cur.fetchall():
            s.add_data(DailyData(datetime.strptime(d[0], "%Y-%m-%d"), d[1], d[2]))
        stock_list.append(s)
    conn.close()

def retrieve_stock_web(dateStart, dateEnd, stock_list):
    # Convert dates to Unix timestamps
    d1 = str(int(time.mktime(time.strptime(dateStart, "%m/%d/%y"))))
    d2 = str(int(time.mktime(time.strptime(dateEnd, "%m/%d/%y"))))
    
    chrome_options = Options()
    chrome_options.add_argument("--headless") 
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_experimental_option('excludeSwitches', ['enable-logging'])

    # AUTOMATIC DRIVER MANAGEMENT - No path needed!
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    
    recordCount = 0
    for stock in stock_list:
        url = f"https://finance.yahoo.com/quote/{stock.symbol}/history?period1={d1}&period2={d2}&interval=1d"
        driver.get(url)
        time.sleep(5) 
        
        soup = BeautifulSoup(driver.page_source, "html.parser")
        table = soup.find('table')
        if table:
            rows = table.find_all('tr')
            for row in rows:
                cols = row.find_all('td')
                if len(cols) >= 6:
                    try:
                        date_obj = datetime.strptime(cols[0].text, "%b %d, %Y")
                        price = float(cols[4].text.replace(',', ''))
                        volume = float(cols[6].text.replace(',', ''))
                        stock.add_data(DailyData(date_obj, price, volume))
                        recordCount += 1
                    except: continue
    driver.quit()
    return recordCount

def import_stock_web_csv(stock_list, symbol, filename):
    for stock in stock_list:
        if stock.symbol == symbol:
            with open(filename, newline='') as f:
                reader = csv.reader(f)
                next(reader) 
                for row in reader:
                    stock.add_data(DailyData(datetime.strptime(row[0], "%Y-%m-%d"), float(row[4]), float(row[6])))