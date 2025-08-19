import pandas as pd
import yfinance as yf
import time
import os

RATINGS_WITH_TICKERS_FILE = 'ratings_with_tickers.csv'
OUTPUT_DATA_DIR = 'financial_data_a'
DOWNLOAD_DELAY = 1.5 

if not os.path.exists(OUTPUT_DATA_DIR):
    os.makedirs(OUTPUT_DATA_DIR)
    print(f"Created directory: '{OUTPUT_DATA_DIR}'")

df = pd.read_csv(RATINGS_WITH_TICKERS_FILE)
unique_tickers = df['ticker'].unique().tolist()
print(f"Found {len(unique_tickers)} unique tickers to process.")

print("\n--- Starting Financial Data Download ---")
successful_downloads = 0
failed_downloads = []

for i, ticker_symbol in enumerate(unique_tickers):
    output_path = os.path.join(OUTPUT_DATA_DIR, f'{ticker_symbol}.csv')
    
    if os.path.exists(output_path):
        print(f"({i+1}/{len(unique_tickers)}) Skipping {ticker_symbol}: Data already exists.")
        continue

    print(f"({i+1}/{len(unique_tickers)}) Downloading data for {ticker_symbol}...")
    
    try:
        ticker = yf.Ticker(ticker_symbol)
        
        q_balance_sheet = ticker.quarterly_balance_sheet
        q_financials = ticker.quarterly_financials
        q_cash_flow = ticker.quarterly_cashflow
        
        a_balance_sheet = ticker.balance_sheet
        a_financials = ticker.financials
        a_cash_flow = ticker.cashflow
        
        if q_balance_sheet.empty and a_balance_sheet.empty:
            print(f"  -> No data found for {ticker_symbol}. Skipping.")
            failed_downloads.append(ticker_symbol)
            continue
            
        all_financials = pd.concat([
            q_balance_sheet, q_financials, q_cash_flow,
            a_balance_sheet, a_financials, a_cash_flow
        ], axis=1)

        combined_financials = all_financials.loc[:, ~all_financials.columns.duplicated()]
        
        combined_financials.to_csv(output_path)
        
        successful_downloads += 1
        print(f"  -> Successfully saved data to '{output_path}'")

    except Exception as e:
        print(f"  -> FAILED to download data for {ticker_symbol}: {e}")
        failed_downloads.append(ticker_symbol)
        
    time.sleep(DOWNLOAD_DELAY)

print(f"Successfully downloaded data for {successful_downloads} tickers.")
if failed_downloads:
    print(f"Failed to download data for {len(failed_downloads)} tickers:")
    print(failed_downloads)

