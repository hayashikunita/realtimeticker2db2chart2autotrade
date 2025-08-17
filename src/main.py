import os
from core.kabucom.kabucom2db import KabucomAPI
from db.realtime2db import save_stock_price
from core.auto.db2autotrade import AutoTrader

def main():
	# 設定
	API_TOKEN = os.getenv("KABUCOM_API_TOKEN", "your_api_token")
	DB_PATH = os.path.join(os.path.dirname(__file__), "..", "db", "stock_data.sqlite")
	SYMBOL = "7203"  # 例: トヨタ自動車
	EXCHANGE = 1     # 東証

	# 1. kabucom2db.py: APIから株価取得
	api = KabucomAPI(token=API_TOKEN)
	price_data = api.get_stock_price(symbol=SYMBOL, exchange=EXCHANGE)
	if not price_data or "CurrentPrice" not in price_data:
		print("株価取得失敗")
		return
	price = price_data["CurrentPrice"]
	timestamp = price_data.get("CurrentPriceTime", None)
	if not timestamp:
		from datetime import datetime
		timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

	# 2. realtime2db.py: DBに格納
	save_stock_price(DB_PATH, SYMBOL, price, timestamp)

	# 3. db2autotrade.py: 自動売買
	trader = AutoTrader(DB_PATH, API_TOKEN)
	# ゴールデンクロス・デッドクロス戦略で自動売買
	trader.cross_strategy(symbol=SYMBOL, short_window=5, long_window=25, qty=1)

if __name__ == "__main__":
	main()
