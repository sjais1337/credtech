import yfinance as yf

msft = yf.Ticker("BMWYY")

print(msft.quarterly_financials)
print(msft.quarterly_balance_sheet)
print(msft.quarterly_cashflow)