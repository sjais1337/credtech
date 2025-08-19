import yfinance as yf
import pandas as pd

data = yf.download('AAPL', period='5y', interval='1d', auto_adjust=True, prepost=True, threads=True, proxy=None)

print(data)