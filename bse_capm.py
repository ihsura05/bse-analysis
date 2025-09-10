import numpy as np
import pandas as pd
import yfinance as yf
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression

stock_ticker = "RELIANCE.BO"
market_ticker = "^BSESN" 
start_date = "2023-07-01"
end_date = "2024-07-01"

stock_data = yf.download(stock_ticker, start=start_date, end=end_date, interval="1mo", auto_adjust=True)
market_data = yf.download(market_ticker, start=start_date, end=end_date, interval="1mo", auto_adjust=True)

stock_prices = stock_data["Close"]
market_prices = market_data["Close"]

returns = pd.concat([stock_prices.pct_change(), market_prices.pct_change()], axis=1)
returns.columns = ["Stock", "Market"]
returns = returns.dropna()

X = returns["Market"].values.reshape(-1, 1)
y = returns["Stock"].values
model = LinearRegression().fit(X, y)

beta = model.coef_[0]
alpha = model.intercept_
r_squared = model.score(X, y)

print(f"Alpha: {alpha:.4f}")
print(f"Beta: {beta:.4f}")
print(f"R-squared: {r_squared:.4f}")

initial_price = stock_prices.iloc[0]
capm_prices = [initial_price]

market_returns = market_prices.pct_change().values

for i in range(1, len(market_prices)):
    market_return = market_returns[i]
    if np.isnan(market_return):  
        market_return = 0
    predicted_return = alpha + beta * market_return
    new_price = capm_prices[-1] * (1 + predicted_return)
    capm_prices.append(new_price)

capm_prices = pd.Series(capm_prices, index=stock_prices.index)

plt.figure(figsize=(12, 6))
plt.plot(stock_prices, label="Actual Reliance Price", color='blue', linewidth=2)
plt.plot(capm_prices, label="CAPM Predicted Price", color='red', linestyle='--', linewidth=2)
plt.title("Reliance Industries: Actual vs CAPM Predicted Prices", fontsize=14)
plt.xlabel("Date", fontsize=12)
plt.ylabel("Price (INR)", fontsize=12)
plt.grid(True, which='both', linestyle='--', linewidth=0.5)
plt.legend(fontsize=12)
plt.tight_layout()

plt.figtext(0.15, 0.75, f"CAPM Parameters:\nAlpha: {alpha:.4f}\nBeta: {beta:.4f}\nR²: {r_squared:.4f}", 
            bbox=dict(facecolor='white', alpha=0.5), fontsize=10)

plt.show()