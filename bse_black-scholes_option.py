import numpy as np
import pandas as pd
import yfinance as yf
import matplotlib.pyplot as plt
from scipy.stats import norm
from datetime import datetime

# Fetch Reliance stock data
stock_ticker = "RELIANCE.BO"
stock_data = yf.download(stock_ticker, period="1y", auto_adjust=True)
stock_prices = stock_data["Close"]

# Get current price (ensure it's a scalar value)
S0 = float(stock_prices.iloc[-1])  # Convert to float to avoid Series formatting issues
print(f"Current Reliance price: {S0:.2f} INR")

# Calculate historical volatility (annualized)
log_returns = np.log(stock_prices / stock_prices.shift(1)).dropna()
sigma = float(log_returns.std() * np.sqrt(252))  # Annualized volatility as float
print(f"Annualized volatility: {sigma:.4f}")

# Parameters for Black-Scholes
r = 0.06  # Risk-free rate (6%)
T = 30/365  # Time to expiry (30 days)

# Create strike prices (±10% from current price)
strikes = np.linspace(S0*0.9, S0*1.1, 5).round(2)
print(f"Strike prices being analyzed: {strikes}")

# Black-Scholes formula for call option
def black_scholes_call(S, K, T, r, sigma):
    d1 = (np.log(S/K) + (r + 0.5*sigma**2)*T) / (sigma*np.sqrt(T))
    d2 = d1 - sigma*np.sqrt(T)
    return S*norm.cdf(d1) - K*np.exp(-r*T)*norm.cdf(d2)

# Calculate theoretical prices
theoretical_prices = [black_scholes_call(S0, K, T, r, sigma) for K in strikes]

# Simulate market prices (replace with real BSE data if available)
np.random.seed(42)
actual_prices = [max(0.1, p * np.random.uniform(0.9, 1.1)) for p in theoretical_prices]  # Ensure positive prices
actual_prices = np.round(actual_prices, 2)

# Create comparison table
comparison = pd.DataFrame({
    'Strike Price (INR)': strikes,
    'Black-Scholes (INR)': np.round(theoretical_prices, 2),
    'Market Price (INR)': actual_prices,
    'Difference (%)': np.round((np.array(actual_prices) - theoretical_prices)/theoretical_prices*100, 2)
})

print("\nOption Price Comparison:")
print(comparison.to_string(index=False))

# Plot comparison
plt.figure(figsize=(12, 6))
bars = plt.bar(np.arange(len(strikes))-0.2, theoretical_prices, width=0.4, label='Black-Scholes')
plt.bar(np.arange(len(strikes))+0.2, actual_prices, width=0.4, label='Market Price', color='orange')

# Add value labels on bars
for bar in bars:
    height = bar.get_height()
    plt.text(bar.get_x() + bar.get_width()/2., height,
             f'{height:.2f}', ha='center', va='bottom')

plt.xticks(np.arange(len(strikes)), strikes)
plt.title(f"Reliance Options Price Comparison\n(Current: ₹{S0:.2f}, {int(T*365)} Days to Expiry, σ={sigma:.2f})")
plt.xlabel("Strike Price (INR)")
plt.ylabel("Option Premium (INR)")
plt.legend()
plt.grid(True, linestyle='--', alpha=0.6)
plt.tight_layout()
plt.show()