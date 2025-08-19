import pandas as pd
from tqdm import tqdm

# --- Configuration ---
INPUT_FILE_PATH = 'enriched.csv'
OUTPUT_FILE_PATH = 'sentiment.csv'

df['sentiment_proxy'] = 0
df.loc[df['rating_diff'] > 0, 'sentiment_proxy'] = 1  # Upgrade
df.loc[df['rating_diff'] < 0, 'sentiment_proxy'] = -1 # Downgrade
