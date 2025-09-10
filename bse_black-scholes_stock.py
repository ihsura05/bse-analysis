# import numpy as np
# import pandas as pd
# import yfinance as yf
# import matplotlib.pyplot as plt
# from scipy.stats import norm

# # Parameters
# stock_ticker = "RELIANCE.BO"
# start_date = "2023-07-01"
# end_date = "2024-07-01"
# lookback_window = 252  # Days to look back for parameter estimation (1 year)
# recalibration_frequency = 5  # Recalibrate every 5 trading days (weekly)

# # Download stock data
# stock_data = yf.download(stock_ticker, start=start_date, end=end_date, auto_adjust=True)
# stock_prices = stock_data["Close"]

# # Calculate log returns for the entire dataset
# log_returns = np.log(stock_prices / stock_prices.shift(1)).dropna()

# # Initial risk-free rate (you might want to make this dynamic too)
# r = 0.07

# # Function to calculate GBM parameters based on historical data
# def calculate_gbm_parameters(prices, returns, lookback_days):
#     """
#     Calculate volatility and other GBM parameters based on recent data
#     """
#     if len(returns) < 20:  # Minimum data requirement
#         return None, None
    
#     # Use recent returns for volatility calculation
#     recent_returns = returns.tail(min(lookback_days, len(returns)))
#     sigma = recent_returns.std() * np.sqrt(252)  # Annualized volatility
    
#     # You could also make risk-free rate dynamic based on recent market conditions
#     # For now, we'll keep it constant
#     current_r = r
    
#     return float(sigma), current_r

# # Initialize simulation
# np.random.seed(42)
# simulated_prices = [stock_prices.iloc[0]]
# volatility_history = []
# dates_history = []

# # Time step
# T = (stock_prices.index[-1] - stock_prices.index[0]).days / 365
# dt = T / len(stock_prices)

# print("Starting weekly recalibrated GBM simulation...")
# print(f"Recalibrating every {recalibration_frequency} trading days")
# print(f"Using {lookback_window} days lookback window for parameter estimation")

# # Simulate prices with weekly recalibration
# for i in range(1, len(stock_prices)):
#     # Check if we need to recalibrate (every 'recalibration_frequency' days)
#     if i % recalibration_frequency == 0 or i == 1:
#         # Get historical data up to current point
#         current_prices = stock_prices.iloc[:i+1]
#         current_returns = log_returns.iloc[:i]
        
#         # Calculate new parameters based on recent data
#         sigma, current_r = calculate_gbm_parameters(current_prices, current_returns, lookback_window)
        
#         if sigma is not None:
#             volatility_history.append(sigma)
#             dates_history.append(stock_prices.index[i])
#             print(f"Day {i}: Recalibrated σ = {sigma:.4f}, r = {current_r:.4f}")
#         else:
#             print(f"Day {i}: Insufficient data for recalibration, using previous parameters")
    
#     # Generate next price using current parameters
#     if sigma is not None:
#         drift = (current_r - 0.5 * sigma**2) * dt
#         shock = sigma * np.sqrt(dt) * np.random.normal()
#         new_price = simulated_prices[-1] * np.exp(drift + shock)
#         simulated_prices.append(new_price)
#     else:
#         # Fallback: use initial estimation if no parameters available
#         initial_sigma = log_returns.std() * np.sqrt(252)
#         drift = (r - 0.5 * initial_sigma**2) * dt
#         shock = initial_sigma * np.sqrt(dt) * np.random.normal()
#         new_price = simulated_prices[-1] * np.exp(drift + shock)
#         simulated_prices.append(new_price)

# # Convert to pandas Series
# simulated_prices = pd.Series(simulated_prices, index=stock_prices.index)

# # Create volatility history DataFrame for plotting
# volatility_df = pd.DataFrame({
#     'Date': dates_history,
#     'Volatility': volatility_history
# })

# # Plotting
# fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10))

# # Plot 1: Price comparison
# ax1.plot(stock_prices, label="Actual Reliance Price", color='blue', linewidth=2)
# ax1.plot(simulated_prices, label="Weekly Recalibrated GBM", color='red', linestyle='--', linewidth=2)
# ax1.set_title("Reliance Industries: Actual vs. Weekly Recalibrated GBM Prices", fontsize=14)
# ax1.set_xlabel("Date", fontsize=12)
# ax1.set_ylabel("Price (INR)", fontsize=12)
# ax1.grid(True, linestyle='--', alpha=0.6)
# ax1.legend(fontsize=12)

# # Add parameter info
# final_sigma = volatility_history[-1] if volatility_history else "N/A"
# ax1.text(0.02, 0.98, 
#          f"Recalibration: Every {recalibration_frequency} days\n"
#          f"Lookback window: {lookback_window} days\n"
#          f"Final σ: {final_sigma:.4f}\n"
#          f"Risk-free rate (r): {r:.2f}",
#          transform=ax1.transAxes, fontsize=10, verticalalignment='top',
#          bbox=dict(facecolor='white', alpha=0.8))

# # Plot 2: Volatility evolution
# if volatility_history:
#     ax2.plot(dates_history, volatility_history, color='green', marker='o', linewidth=2, markersize=4)
#     ax2.set_title("Evolution of Estimated Volatility (σ) Over Time", fontsize=14)
#     ax2.set_xlabel("Date", fontsize=12)
#     ax2.set_ylabel("Annualized Volatility", fontsize=12)
#     ax2.grid(True, linestyle='--', alpha=0.6)
    
#     # Add statistics
#     avg_vol = np.mean(volatility_history)
#     vol_std = np.std(volatility_history)
#     ax2.text(0.02, 0.98, 
#              f"Average σ: {avg_vol:.4f}\n"
#              f"σ std dev: {vol_std:.4f}\n"
#              f"Min σ: {min(volatility_history):.4f}\n"
#              f"Max σ: {max(volatility_history):.4f}",
#              transform=ax2.transAxes, fontsize=10, verticalalignment='top',
#              bbox=dict(facecolor='white', alpha=0.8))

# plt.tight_layout()
# plt.show()

# # Print summary statistics
# print("\n" + "="*50)
# print("SIMULATION SUMMARY")
# print("="*50)
# print(f"Total recalibrations: {len(volatility_history)}")
# if volatility_history:
#     print(f"Average volatility: {np.mean(volatility_history):.4f}")
#     print(f"Volatility range: {min(volatility_history):.4f} - {max(volatility_history):.4f}")

# # Calculate simulation accuracy metrics
# actual_final = stock_prices.iloc[-1]
# simulated_final = simulated_prices.iloc[-1]
# percentage_error = abs(actual_final - simulated_final) / actual_final * 100

# print(f"\nFinal Price Comparison:")
# print(f"Actual final price: ₹{actual_final:.2f}")
# print(f"Simulated final price: ₹{simulated_final:.2f}")
# print(f"Absolute percentage error: {percentage_error:.2f}%")

# # Calculate path correlation
# correlation = np.corrcoef(stock_prices.values, simulated_prices.values)[0, 1]
# print(f"Path correlation: {correlation:.4f}")

import numpy as np
import pandas as pd
import yfinance as yf
import matplotlib.pyplot as plt
from scipy.stats import norm

# Parameters
stock_ticker = "RELIANCE.BO"
start_date = "2023-07-01"
end_date = "2024-07-01"
lookback_window = 252  # Days to look back for parameter estimation (1 year)
recalibration_frequency = 22  # Recalibrate every 22 trading days (monthly)

# Download stock data
stock_data = yf.download(stock_ticker, start=start_date, end=end_date, auto_adjust=True)
stock_prices = stock_data["Close"]

# Calculate log returns for the entire dataset
log_returns = np.log(stock_prices / stock_prices.shift(1)).dropna()

# Initial risk-free rate (you might want to make this dynamic too)
r = 0.07

# Function to calculate GBM parameters based on historical data
def calculate_gbm_parameters(prices, returns, lookback_days):
    """
    Calculate volatility and other GBM parameters based on recent data
    """
    if len(returns) < 20:  # Minimum data requirement
        return None, None
    
    # Use recent returns for volatility calculation
    recent_returns = returns.tail(min(lookback_days, len(returns)))
    sigma = recent_returns.std() * np.sqrt(252)  # Annualized volatility
    
    # You could also make risk-free rate dynamic based on recent market conditions
    # For now, we'll keep it constant
    current_r = r
    
    return float(sigma), current_r

# Initialize simulation
np.random.seed(42)
simulated_prices = [stock_prices.iloc[0]]
volatility_history = []
dates_history = []

# Time step
T = (stock_prices.index[-1] - stock_prices.index[0]).days / 365
dt = T / len(stock_prices)

print("Starting monthly recalibrated GBM simulation...")
print(f"Recalibrating every {recalibration_frequency} trading days")
print(f"Using {lookback_window} days lookback window for parameter estimation")

# Simulate prices with weekly recalibration
for i in range(1, len(stock_prices)):
    # Check if we need to recalibrate (every 'recalibration_frequency' days)
    if i % recalibration_frequency == 0 or i == 1:
        # Get historical data up to current point
        current_prices = stock_prices.iloc[:i+1]
        current_returns = log_returns.iloc[:i]
        
        # Calculate new parameters based on recent data
        sigma, current_r = calculate_gbm_parameters(current_prices, current_returns, lookback_window)
        
        if sigma is not None:
            volatility_history.append(sigma)
            dates_history.append(stock_prices.index[i])
            print(f"Day {i}: Monthly recalibration - σ = {sigma:.4f}, r = {current_r:.4f}")
        else:
            print(f"Day {i}: Insufficient data for recalibration, using previous parameters")
    
    # Generate next price using current parameters
    if sigma is not None:
        drift = (current_r - 0.5 * sigma**2) * dt
        shock = sigma * np.sqrt(dt) * np.random.normal()
        new_price = simulated_prices[-1] * np.exp(drift + shock)
        simulated_prices.append(new_price)
    else:
        # Fallback: use initial estimation if no parameters available
        initial_sigma = log_returns.std() * np.sqrt(252)
        drift = (r - 0.5 * initial_sigma**2) * dt
        shock = initial_sigma * np.sqrt(dt) * np.random.normal()
        new_price = simulated_prices[-1] * np.exp(drift + shock)
        simulated_prices.append(new_price)

# Convert to pandas Series
simulated_prices = pd.Series(simulated_prices, index=stock_prices.index)

# Create volatility history DataFrame for plotting
volatility_df = pd.DataFrame({
    'Date': dates_history,
    'Volatility': volatility_history
})

# Plotting
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10))

# Plot 1: Price comparison
ax1.plot(stock_prices, label="Actual Reliance Price", color='blue', linewidth=2)
ax1.plot(simulated_prices, label="Monthly Recalibrated GBM", color='red', linestyle='--', linewidth=2)
ax1.set_title("Reliance Industries: Actual vs. Monthly Recalibrated GBM Prices", fontsize=14)
ax1.set_xlabel("Date", fontsize=12)
ax1.set_ylabel("Price (INR)", fontsize=12)
ax1.grid(True, linestyle='--', alpha=0.6)
ax1.legend(fontsize=12)

# Add parameter info
final_sigma = volatility_history[-1] if volatility_history else "N/A"
ax1.text(0.02, 0.98, 
         f"Recalibration: Every {recalibration_frequency} days (Monthly)\n"
         f"Lookback window: {lookback_window} days\n"
         f"Final σ: {final_sigma:.4f}\n"
         f"Risk-free rate (r): {r:.2f}",
         transform=ax1.transAxes, fontsize=10, verticalalignment='top',
         bbox=dict(facecolor='white', alpha=0.8))

# Plot 2: Volatility evolution
if volatility_history:
    ax2.plot(dates_history, volatility_history, color='green', marker='o', linewidth=2, markersize=4)
    ax2.set_title("Evolution of Estimated Volatility (σ) Over Time", fontsize=14)
    ax2.set_xlabel("Date", fontsize=12)
    ax2.set_ylabel("Annualized Volatility", fontsize=12)
    ax2.grid(True, linestyle='--', alpha=0.6)
    
    # Add statistics
    avg_vol = np.mean(volatility_history)
    vol_std = np.std(volatility_history)
    ax2.text(0.02, 0.98, 
             f"Average σ: {avg_vol:.4f}\n"
             f"σ std dev: {vol_std:.4f}\n"
             f"Min σ: {min(volatility_history):.4f}\n"
             f"Max σ: {max(volatility_history):.4f}",
             transform=ax2.transAxes, fontsize=10, verticalalignment='top',
             bbox=dict(facecolor='white', alpha=0.8))

plt.tight_layout()
plt.show()

# Print summary statistics
print("\n" + "="*50)
print("SIMULATION SUMMARY")
print("="*50)
print(f"Total recalibrations: {len(volatility_history)}")
if volatility_history:
    print(f"Average volatility: {np.mean(volatility_history):.4f}")
    print(f"Volatility range: {min(volatility_history):.4f} - {max(volatility_history):.4f}")

# Calculate simulation accuracy metrics
actual_final = stock_prices.iloc[-1]
simulated_final = simulated_prices.iloc[-1]
percentage_error = abs(actual_final - simulated_final) / actual_final * 100

print(f"\nFinal Price Comparison:")
print(f"Actual final price: ₹{actual_final:.2f}")
print(f"Simulated final price: ₹{simulated_final:.2f}")
print(f"Absolute percentage error: {percentage_error:.2f}%")

# Calculate path correlation
correlation = np.corrcoef(stock_prices.values, simulated_prices.values)[0, 1]
print(f"Path correlation: {correlation:.4f}")