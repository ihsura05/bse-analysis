import pandas as pd
import matplotlib.pyplot as plt
import yfinance as yf

# Set up the analysis with basic style
plt.rcParams['figure.figsize'] = [12, 6]

# 1. Gather BSE data
def get_bse_data(tickers, start_date, end_date):
    """
    Fetch BSE data using yfinance
    BSE tickers need '.BO' suffix (Bombay Stock Exchange)
    """
    data = yf.download(tickers, start=start_date, end=end_date)['Close']
    return data

# Example BSE tickers (add .BO suffix)
tickers = ['RELIANCE.BO', 'TCS.BO', 'HDFCBANK.BO', 'INFY.BO', 'BHARTIARTL.BO']
start_date = '2023-01-01'
end_date = '2024-01-01'

# Get the data
prices = get_bse_data(tickers, start_date, end_date)

# 2. Calculate rolling statistics and deviations
window_size = 30  # 30-day rolling window

# Calculate rolling mean and standard deviation
rolling_mean = prices.rolling(window=window_size).mean()
rolling_std = prices.rolling(window=window_size).std()

# Calculate deviation from mean (in %)
deviation = ((prices - rolling_mean) / rolling_mean) * 100

# 3. Visualize actual prices and rolling statistics
def plot_asset(asset_name):
    """Plot actual price, rolling mean, and deviation for one asset"""
    fig, (ax1, ax2) = plt.subplots(2, 1, gridspec_kw={'height_ratios': [2, 1]})
    
    # Plot price and rolling mean
    ax1.plot(prices[asset_name], label='Actual Price', color='blue')
    ax1.plot(rolling_mean[asset_name], label=f'{window_size}-Day Rolling Mean', color='orange')
    ax1.fill_between(prices.index, 
                    rolling_mean[asset_name] - rolling_std[asset_name], 
                    rolling_mean[asset_name] + rolling_std[asset_name], 
                    color='orange', alpha=0.2)
    ax1.set_title(f'{asset_name.replace(".BO", "")} - Price and Rolling Statistics')
    ax1.set_ylabel('Price (INR)')
    ax1.legend()
    
    # Plot deviation
    ax2.plot(deviation[asset_name], label='Deviation from Mean (%)', color='green')
    ax2.axhline(0, color='gray', linestyle='--')
    ax2.set_title('Deviation from Rolling Mean')
    ax2.set_ylabel('Deviation (%)')
    ax2.legend()
    
    plt.tight_layout()
    plt.show()

# Plot for each asset
for asset in tickers:
    plot_asset(asset)

# 4. Show correlation matrix
def plot_correlation_matrix():
    """Plot correlation matrix for the period"""
    returns = prices.pct_change().dropna()
    corr_matrix = returns.corr()
    
    plt.figure()
    plt.imshow(corr_matrix, cmap='coolwarm', vmin=-1, vmax=1)
    plt.colorbar()
    plt.xticks(range(len(tickers)), [t.replace('.BO', '') for t in tickers], rotation=45)
    plt.yticks(range(len(tickers)), [t.replace('.BO', '') for t in tickers])
    plt.title('Correlation Matrix')
    plt.show()

plot_correlation_matrix()