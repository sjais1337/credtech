import pandas as pd
import yfinance as yf
import numpy as np
from tqdm import tqdm

MACRO_FILES = {
    'GDP': 'GDPC1.csv',
    'INTEREST_RATE': 'DFF.csv',
    'INFLATION': 'CPIAUCSL.csv'
}
INPUT_FILE_PATH = 'final_dataset.csv'
OUTPUT_FILE_PATH = 'enriched.csv'

STOCK_FEATURE_WINDOW = 90

df = pd.read_csv(INPUT_FILE_PATH)
df['rating_date'] = pd.to_datetime(df['rating_date'])

print("\n--- Loading Macroeconomic Data from Local CSVs ---")
macro_data_list = []
for name, file_path in MACRO_FILES.items():
    macro_series_df = pd.read_csv(file_path)
    macro_series_df.columns = ['date', name]
    macro_series_df['date'] = pd.to_datetime(macro_series_df['date'])
    macro_series_df.set_index('date', inplace=True)
    macro_data_list.append(macro_series_df)

macro_df = pd.concat(macro_data_list, axis=1).reset_index()

macro_df.fillna(method='ffill', inplace=True)

print("Macro data loaded. Merging with main dataset...")

df.sort_values('rating_date', inplace=True)
macro_df.sort_values('date', inplace=True)

df = pd.merge_asof(
    df,
    macro_df,
    left_on='rating_date',
    right_on='date',
    direction='backward'
)
df.drop(columns=['date'], inplace=True)
print("Macro data successfully merged.")


print("\n--- Engineering Stock-Based Features ---")
unique_tickers = df['ticker'].unique().tolist()

print(f"Downloading historical stock prices for {len(unique_tickers)} tickers...")
stock_data = yf.download(unique_tickers, start=df['rating_date'].min(), progress=False, auto_adjust=True)['Close']
print("Stock price download complete.")

def calculate_stock_features(row):
    ticker = row['ticker']
    rating_date = row['rating_date']
    
    prices = stock_data.get(ticker)
    if prices is None:
        return pd.Series([np.nan, np.nan])

    end_date = rating_date
    start_date = end_date - pd.Timedelta(days=STOCK_FEATURE_WINDOW)
    
    window_prices = prices.loc[start_date:end_date]
    
    if len(window_prices) < 20:
        return pd.Series([np.nan, np.nan])
        
    daily_returns = window_prices.pct_change().dropna()
    
    volatility = daily_returns.std()
    
    # 2. Momentum (total return over the window)
    momentum = (window_prices.iloc[-1] / window_prices.iloc[0]) - 1
    
    return pd.Series([volatility, momentum])

tqdm.pandas(desc="Calculating stock features")
df[['volatility', 'momentum']] = df.progress_apply(calculate_stock_features, axis=1)

print("Stock feature calculation complete.")

print("\n--- Finalizing the Enriched Dataset ---")
df.dropna(subset=['volatility', 'momentum'], inplace=True)

print(f"Created a final, enriched dataset with {len(df)} training examples.")
print("Final columns:", df.columns.tolist())

df.to_csv(OUTPUT_FILE_PATH, index=False)
print(f"\nEnriched training dataset saved to '{OUTPUT_FILE_PATH}'")
print("\nSample of the final data:")
print(df.head())