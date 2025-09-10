import numpy as np
import pandas as pd
import yfinance as yf
import matplotlib.pyplot as plt
from scipy.stats import norm

# Download Reliance stock data
stock_ticker = "RELIANCE.BO"
start_date = "2023-07-01"
end_date = "2024-07-01"
stock_data = yf.download(stock_ticker, start=start_date, end=end_date, auto_adjust=True)
stock_prices = stock_data["Close"]

# Calculate log returns and volatility (σ)
log_returns = np.log(stock_prices / stock_prices.shift(1)).dropna()
sigma = log_returns.std() * np.sqrt(252)  # Annualized volatility (convert to float)
sigma = float(sigma)  # Ensure sigma is a scalar, not a Series

# Risk-free rate (approximate with Indian 10Y bond yield ~7%)
r = 0.07  

# Time parameters (in years)
T = (stock_prices.index[-1] - stock_prices.index[0]).days / 365
dt = T / len(stock_prices)  # Time step

# Simulate stock price using GBM (Geometric Brownian Motion)
np.random.seed(42)  # For reproducibility
simulated_prices = [stock_prices.iloc[0]]

for i in range(1, len(stock_prices)):
    drift = (r - 0.5 * sigma**2) * dt
    shock = sigma * np.sqrt(dt) * np.random.normal()
    new_price = simulated_prices[-1] * np.exp(drift + shock)
    simulated_prices.append(new_price)

simulated_prices = pd.Series(simulated_prices, index=stock_prices.index)

# Plot actual vs. simulated prices
plt.figure(figsize=(12, 6))
plt.plot(stock_prices, label="Actual Reliance Price", color='blue', linewidth=2)
plt.plot(simulated_prices, label="GBM Simulated Price", color='green', linestyle='--', linewidth=2)
plt.title("Reliance Industries: Actual vs. GBM Simulated Prices", fontsize=14)
plt.xlabel("Date", fontsize=12)
plt.ylabel("Price (INR)", fontsize=12)
plt.grid(True, linestyle='--', alpha=0.6)
plt.legend(fontsize=12)

# Add parameters to the plot (now using scalar sigma)
plt.figtext(0.15, 0.75, 
            f"GBM Parameters:\nVolatility (σ): {sigma:.4f}\nRisk-free rate (r): {r:.2f}",
            bbox=dict(facecolor='white', alpha=0.5), fontsize=10)

plt.tight_layout()
plt.show()