import sqlite3
import matplotlib.pyplot as plt
from datetime import datetime

def plot_chart(db_path, symbol, short_window=5, long_window=25):
	conn = sqlite3.connect(db_path)
	c = conn.cursor()
	c.execute("SELECT price, timestamp FROM stock_prices WHERE symbol=? ORDER BY timestamp ASC", (symbol,))
	rows = c.fetchall()
	conn.close()
	if not rows:
		print("データがありません")
		return
	prices = [row[0] for row in rows]
	times = [datetime.strptime(row[1], "%Y-%m-%d %H:%M:%S") for row in rows]

	def moving_average(prices, window):
		return [sum(prices[max(0,i-window+1):i+1])/min(window,i+1) for i in range(len(prices))]

	short_ma = moving_average(prices, short_window)
	long_ma = moving_average(prices, long_window)

	plt.figure(figsize=(12,6))
	plt.plot(times, prices, label="Price", color="blue")
	plt.plot(times, short_ma, label=f"MA{short_window}", color="orange")
	plt.plot(times, long_ma, label=f"MA{long_window}", color="green")
	plt.title(f"{symbol} 株価チャート")
	plt.xlabel("日時")
	plt.ylabel("価格")
	plt.legend()
	plt.grid(True)
	plt.tight_layout()
	plt.show()
