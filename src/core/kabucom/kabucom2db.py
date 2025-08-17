import requests

class KabucomAPI:
	def __init__(self, token: str, base_url: str = "https://kabusapi.kabu.co.jp"):
		self.token = token
		self.base_url = base_url
		self.headers = {
			"X-API-KEY": self.token,
			"Content-Type": "application/json"
		}

	def get_stock_price(self, symbol: str, exchange: int = 1):
		"""
		指定した銘柄コード(symbol)の株価情報を取得します。
		exchange: 1=東証, 3=名証, 5=福証, 6=札証
		"""
		url = f"{self.base_url}/api/market/{symbol}@{exchange}/price"
		response = requests.get(url, headers=self.headers)
		if response.status_code == 200:
			return response.json()
		else:
			print(f"Error: {response.status_code} {response.text}")
			return None
