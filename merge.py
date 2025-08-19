import pandas as pd

RATINGS_FILE_PATH = 'issuer_level_ratings_cleaned.csv' 
TICKER_MAP_FILE_PATH = 'ticker_mapping.csv'
OUTPUT_FILE_PATH = 'ratings_with_tickers.csv'

print("Loading datasets...")
ratings_df = pd.read_csv(RATINGS_FILE_PATH)
print(f"Loaded {len(ratings_df)} ratings from '{RATINGS_FILE_PATH}'")

ticker_map_df = pd.read_csv(TICKER_MAP_FILE_PATH)
print(f"Loaded {len(ticker_map_df)} ticker mappings from '{TICKER_MAP_FILE_PATH}'")

ticker_map_df = ticker_map_df[['Original Company Name', 'Found Ticker']].copy()
ticker_map_df.rename(columns={'Original Company Name': 'company_name', 'Found Ticker': 'ticker'}, inplace=True)

ticker_map_df.drop_duplicates(subset=['company_name'], keep='first', inplace=True)

print("\nMerging the ratings data with the ticker map...")

merged_df = pd.merge(
    ratings_df,
    ticker_map_df,
    on='company_name',
    how='left'
)

print("Merge complete.")

successful_matches = merged_df['ticker'].notna().sum()
total_ratings = len(merged_df)

print(f"\nSuccessfully matched tickers for {successful_matches} out of {total_ratings} rating entries.")
print(f"Match rate: {successful_matches / total_ratings:.2%}")

final_df = merged_df.dropna(subset=['ticker']).copy()

print(f"Kept {len(final_df)} ratings with valid tickers for the next step.")

final_df.to_csv(OUTPUT_FILE_PATH, index=False)

print(f"\nFinal dataset saved to '{OUTPUT_FILE_PATH}'")
print("\nSample of the final merged data:")
print(final_df.head())

