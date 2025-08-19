import pandas as pd
import os
from tqdm import tqdm

RATINGS_FILE_PATH = 'ratings_with_tickers.csv'
FINANCIAL_DATA_DIR = 'financial_data_a'
OUTPUT_FILE_PATH = 'final_training_dataset.csv'

print(f"Loading ratings data from '{RATINGS_FILE_PATH}'...")
ratings_df = pd.read_csv(RATINGS_FILE_PATH)
ratings_df['rating_action_date'] = pd.to_datetime(ratings_df['rating_action_date'])

RATIO_METRICS = {
    # Liquidity
    'currentRatio': 'Current Assets',
    'quickRatio': ['Cash And Cash Equivalents', 'Receivables', 'Current Liabilities'], # (Cash + Receivables) / Current Liabilities
    'cashRatio': ['Cash And Cash Equivalents', 'Current Liabilities'], # Cash / Current Liabilities
    # Profitability
    'grossProfitMargin': ['Gross Profit', 'Total Revenue'],
    'operatingProfitMargin': ['Operating Income', 'Total Revenue'],
    'netProfitMargin': ['Net Income', 'Total Revenue'],
    'returnOnAssets': ['Net Income', 'Total Assets'],
    'returnOnEquity': ['Net Income', 'Stockholders Equity'],
    # Debt
    'debtRatio': ['Total Debt', 'Total Assets'],
    'debtEquityRatio': ['Total Debt', 'Stockholders Equity'],
    # Operating Performance
    'assetTurnover': ['Total Revenue', 'Total Assets'],
    # Cash Flow
    'operatingCashFlowPerShare': ['Operating Cash Flow', 'Share Issued'],
    'freeCashFlowPerShare': ['Free Cash Flow', 'Share Issued']
}

final_data = []

for _, rating_row in tqdm(ratings_df.iterrows(), total=len(ratings_df), desc="Processing ratings"):
    ticker = rating_row['ticker']
    rating_date = rating_row['rating_action_date']
    
    financial_file_path = os.path.join(FINANCIAL_DATA_DIR, f'{ticker}.csv')
    
    if not os.path.exists(financial_file_path):
        continue

    try:
        financial_df = pd.read_csv(financial_file_path, index_col=0)
        financial_df.columns = pd.to_datetime(financial_df.columns)

        relevant_dates = financial_df.columns[financial_df.columns < rating_date]
        
        if not relevant_dates.empty:
            latest_financial_date = relevant_dates.max()
            financial_data_column = financial_df[latest_financial_date]
        else:
            continue 

        features = {
            'company_name': rating_row['company_name'],
            'ticker': ticker,
            'rating_date': rating_date,
            'rating_numerical_score': rating_row['rating_numerical_score']
        }
        
        def get_value(metric_name):
            if metric_name in financial_data_column.index:
                return financial_data_column.loc[metric_name]
            return None

        current_assets = get_value('Current Assets')
        current_liabilities = get_value('Current Liabilities')
        if current_assets and current_liabilities and current_liabilities > 0:
            features['currentRatio'] = current_assets / current_liabilities

        cash = get_value('Cash And Cash Equivalents')
        receivables = get_value('Receivables')
        if cash and receivables and current_liabilities and current_liabilities > 0:
            features['quickRatio'] = (cash + receivables) / current_liabilities
            
        if cash and current_liabilities and current_liabilities > 0:
            features['cashRatio'] = cash / current_liabilities

        gross_profit = get_value('Gross Profit')
        total_revenue = get_value('Total Revenue')
        if gross_profit and total_revenue and total_revenue > 0:
            features['grossProfitMargin'] = gross_profit / total_revenue
            
        op_income = get_value('Operating Income')
        if op_income and total_revenue and total_revenue > 0:
            features['operatingProfitMargin'] = op_income / total_revenue

        net_income = get_value('Net Income')
        if net_income and total_revenue and total_revenue > 0:
            features['netProfitMargin'] = net_income / total_revenue

        total_assets = get_value('Total Assets')
        if net_income and total_assets and total_assets > 0:
            features['returnOnAssets'] = net_income / total_assets

        equity = get_value('Stockholders Equity')
        if net_income and equity and equity > 0:
            features['returnOnEquity'] = net_income / equity

        total_debt = get_value('Total Debt')
        if total_debt and total_assets and total_assets > 0:
            features['debtRatio'] = total_debt / total_assets
            
        if total_debt and equity and equity > 0:
            features['debtEquityRatio'] = total_debt / equity

        if total_revenue and total_assets and total_assets > 0:
            features['assetTurnover'] = total_revenue / total_assets

        op_cash_flow = get_value('Operating Cash Flow')
        shares = get_value('Share Issued')
        if op_cash_flow and shares and shares > 0:
            features['operatingCashFlowPerShare'] = op_cash_flow / shares
            
        free_cash_flow = get_value('Free Cash Flow')
        if free_cash_flow and shares and shares > 0:
            features['freeCashFlowPerShare'] = free_cash_flow / shares

        final_data.append(features)

    except Exception as e:
        continue

print("\n--- Creating Final DataFrame ---")
final_df = pd.DataFrame(final_data)

final_df.dropna(how='all', subset=RATIO_METRICS.keys(), inplace=True)

print(f"Created a final dataset with {len(final_df)} training examples.")
print(f"Number of features: {len(final_df.columns) - 4}")

final_df.to_csv(OUTPUT_FILE_PATH, index=False)
print(f"\nFinal training dataset saved to '{OUTPUT_FILE_PATH}'")
print("\nSample of the final data:")
print(final_df.head())

