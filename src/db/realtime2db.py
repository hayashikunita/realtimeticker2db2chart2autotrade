import sqlite3
from datetime import datetime

def save_stock_price(db_path: str, symbol: str, price: float, timestamp: str):
	"""
	株価情報をDBに保存します。
	"""
	conn = sqlite3.connect(db_path)
	c = conn.cursor()
	c.execute('''CREATE TABLE IF NOT EXISTS stock_prices (
		id INTEGER PRIMARY KEY AUTOINCREMENT,
		symbol TEXT,
		price REAL,
		timestamp TEXT
	)''')
	c.execute('INSERT INTO stock_prices (symbol, price, timestamp) VALUES (?, ?, ?)',
			  (symbol, price, timestamp))
	conn.commit()
	conn.close()
