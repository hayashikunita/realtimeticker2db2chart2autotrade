import sqlite3
import os
import requests
from datetime import datetime

class AutoTrader:
	def __init__(self, db_path, api_token, base_url="https://kabusapi.kabu.com"):
		self.db_path = db_path
		self.api_token = api_token
		self.base_url = base_url
		self.headers = {
			"X-API-KEY": self.api_token,
			"Content-Type": "application/json"
		}

	def get_latest_price(self, symbol):
		conn = sqlite3.connect(self.db_path)
		c = conn.cursor()
		c.execute("SELECT price, timestamp FROM stock_prices WHERE symbol=? ORDER BY timestamp DESC LIMIT 1", (symbol,))
		row = c.fetchone()
		conn.close()
		if row:
			return {"price": row[0], "timestamp": row[1]}
		return None

	def order_stock(self, symbol, side, qty, price=None, exchange=1):
		"""
		kabusapiの現物注文APIを使って注文を発行します。
		side: '1'=買い, '2'=売り
		qty: 注文数量
		price: 指値価格（Noneなら成行）
		"""
		url = f"{self.base_url}/api/sendorder"
		payload = {
			"Password": os.getenv("KABU_PASSWORD", "your_password"),
			"Symbol": symbol,
			"Exchange": exchange,
			"SecurityType": 1,
			"Side": side,
			"Qty": qty,
			"Price": price if price else 0,
			"AccountType": 4,
			"ExpireDay": 0,
			"FrontOrderType": 10 if price else 20
		}
		response = requests.post(url, headers=self.headers, json=payload)
		if response.status_code == 200:
			print("注文成功", response.json())
			return response.json()
		else:
			print("注文失敗", response.status_code, response.text)
			return None

	def get_prices(self, symbol, limit=50):
		"""
		指定銘柄の最新limit件の価格リストを取得
		"""
		conn = sqlite3.connect(self.db_path)
		c = conn.cursor()
		c.execute("SELECT price FROM stock_prices WHERE symbol=? ORDER BY timestamp DESC LIMIT ?", (symbol, limit))
		rows = c.fetchall()
		conn.close()
		return [row[0] for row in rows][::-1]  # 昇順（古い→新しい）

	def moving_average(self, prices, window):
		if len(prices) < window:
			return None
		return sum(prices[-window:]) / window

	def cross_strategy(self, symbol, short_window=5, long_window=25, qty=1):
		prices = self.get_prices(symbol, limit=max(short_window, long_window)+1)
		if len(prices) < long_window+1:
			print("十分な株価データがありません")
			return
		short_ma_prev = self.moving_average(prices[:-1], short_window)
		long_ma_prev = self.moving_average(prices[:-1], long_window)
		short_ma_now = self.moving_average(prices, short_window)
		long_ma_now = self.moving_average(prices, long_window)
		latest_price = prices[-1]

		# ゴールデンクロス判定
		if short_ma_prev < long_ma_prev and short_ma_now > long_ma_now:
			print(f"ゴールデンクロス: {symbol}を{latest_price}円で買い注文")
			self.order_stock(symbol, side=1, qty=qty)
		# デッドクロス判定
		elif short_ma_prev > long_ma_prev and short_ma_now < long_ma_now:
			print(f"デッドクロス: {symbol}を{latest_price}円で売り注文")
			self.order_stock(symbol, side=2, qty=qty)
		else:
			print(f"クロスなし: {symbol} 最新価格 {latest_price}円")
