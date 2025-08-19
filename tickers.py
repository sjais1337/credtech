import pandas as pd
from thefuzz import process, fuzz
import yfinance as yf
import time
import re
import csv
data = pd.read_csv('./issuer_level_ratings_cleaned.csv')

n = 5000 

top_n_companies = data['company_name'].value_counts().head(n).index
top_companies_df = data[data['company_name'].isin(top_n_companies)].copy()
companies = top_n_companies.tolist()

TICKER_FILE_PATH = 'tickers3.txt'
OUTPUT_FILE_PATH = 'ticker_mapping.csv'

COMPANY_NAMES_TO_FIND = companies
SCORE_CUTOFF = 85 

def load_tickers(file_path):
    df = pd.read_csv(file_path, sep='|')
    df = df[['Symbol', 'Security Name']].copy()
    df.dropna(inplace=True)
    return df

ticker_df = load_tickers(TICKER_FILE_PATH)
security_names = ticker_df['Security Name'].tolist()
print(f"Successfully loaded {len(ticker_df)} tickers.\n")


def standardize_name(name):
    """Cleans a company name for better matching."""
    name = name.strip().upper()
    name = re.sub(r'\s*\([^)]*\)', '', name) # Remove text in parentheses
    suffixes = ['LLC', 'INC', 'CORP', 'CORPORATION', 'COMPANY', 'LTD', 'GROUP']
    for suffix in suffixes:
        name = re.sub(r'(\s*,)?\s*' + suffix + r'\.?$', '', name)
    return name.strip()

with open(OUTPUT_FILE_PATH, 'w', newline='', encoding='utf-8') as outfile:
    writer = csv.writer(outfile)
    writer.writerow(['Original Company Name', 'Found Ticker', 'Matched Security Name'])

    for company_name in COMPANY_NAMES_TO_FIND:
        print(f"--- Searching for: {company_name} ---")
        
        search_name = standardize_name(company_name)
        
        best_match = process.extractOne(search_name, security_names, scorer=fuzz.token_set_ratio)
        
        if best_match and best_match[1] >= SCORE_CUTOFF:
            match_name = best_match[0]
            match_score = best_match[1]
            
            potential_ticker = ticker_df[ticker_df['Security Name'] == match_name]['Symbol'].iloc[0]
            
            print(f"SUCCESS: Found '{match_name}' (Ticker: {potential_ticker}) with score {match_score}")
            
            writer.writerow([company_name, potential_ticker, match_name])

        else:
            print("No suitable match found.\n")

print(f"Results have been saved to '{OUTPUT_FILE_PATH}'")