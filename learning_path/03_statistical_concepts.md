# 03 — Statistical Concepts for HFT

Quantify market behavior using statistics. This module takes **3–4 hours**.

---

## Part 1: Time Series Basics

### What Is a Time Series?

Ordered sequence of values (prices, returns, volumes) over time:

```python
import pandas as pd
import numpy as np

# Price time series
prices = pd.Series(
    [150.00, 150.05, 149.98, 150.10, 150.02],
    index=pd.date_range('2024-01-01', periods=5, freq='1T')
)

print(prices)
# 2024-01-01 00:00:00    150.00
# 2024-01-01 00:01:00    150.05
# 2024-01-01 00:02:00    149.98
# 2024-01-01 00:03:00    150.10
# 2024-01-01 00:04:00    150.02
```

### Returns vs. Prices

**Returns** (percent changes) are more useful than prices:

```python
# Prices can't be compared directly (AAPL $150 vs GOOG $2800)
# Returns are normalized

returns = prices.pct_change()  # % change each period
# Returns: [NaN, 0.033%, -0.047%, 0.080%, -0.053%]

# Log returns (more mathematically convenient)
log_returns = np.log(prices / prices.shift(1))
# Similar to pct_change for small values
```

### Why Log Returns?

```python
# Scenario: Stock goes 100 → 110 → 100
pct_returns = [0.10, -0.0909]  # 10%, -9.09%
total_return = (1.10 * 0.909) - 1  # 0.00%, ends where it started ✓

log_returns = [0.0953, -0.0953]  # 9.53%, -9.53%
total_return_log = sum(log_returns)  # 0%, perfectly symmetric ✓
```

Log returns sum to total return, making analysis cleaner.

---

## Part 2: Volatility

### Definition

**Volatility** = standard deviation of returns. Measures how much prices bounce around.

```python
import numpy as np

returns = np.array([0.01, -0.005, 0.02, -0.01, 0.015])

# Daily volatility
daily_vol = np.std(returns)  # 0.0127 = 1.27%

# Annualized volatility (assume 252 trading days/year)
annual_vol = daily_vol * np.sqrt(252)  # 20.1%

print(f"Daily vol: {daily_vol:.2%}")
print(f"Annual vol: {annual_vol:.2%}")
```

### Volatility Scales with √T

Why multiply by √252 (not 252)?

```
Reason: Random walk theory
If returns are i.i.d. (independent):
    var(sum of n returns) = n × var(single return)
    std(sum) = √n × std(single)
    
So: Annual vol = √252 × daily vol
```

### Realized vs. Implied Volatility

- **Realized:** Historical volatility (what happened)
- **Implied:** From option prices (what market expects)

If implied > realized → Market expects more movement ahead

---

## Part 3: Autocorrelation (Mean Reversion vs. Momentum)

### Definition

**Autocorrelation** = correlation of a time series with itself, lagged:

```python
def autocorrelation(series, lag=1):
    """How much does today correlate with yesterday?"""
    return series.autocorr(lag=lag)

returns = np.array([0.01, -0.005, 0.02, -0.01, 0.015, -0.008])
ac1 = autocorrelation(returns, lag=1)  # r[t] vs r[t-1]

# Interpretation:
# ac1 > 0: Positive autocorrelation (momentum: up days followed by up days)
# ac1 < 0: Negative autocorrelation (mean reversion: up days followed by down days)
# ac1 ≈ 0: No autocorrelation (random walk)
```

### Market Evidence

**Equities (daily):**
- Slight negative autocorrelation (-0.02 to -0.05)
- Weak mean reversion tendency

**High-frequency (microseconds):**
- Strong negative autocorrelation (-0.3 to -0.7)
- **Bid-ask bounce:** Buy at ask, sell at bid, reverts down
- **This is the main HFT signal!**

### Code Example

```python
# Simulate order flow + bid-ask bounce
n = 1000
bid_price = 150.00

# Random buys/sells
order_flow = np.random.choice([-1, 1], n)  # -1=sell, +1=buy
bid_ask_bounces = order_flow * 0.01  # Price bounces by spread

# Returns exhibit negative autocorrelation
returns = bid_ask_bounces
ac = returns[:-1].dot(returns[1:]) / (np.std(returns) ** 2 * len(returns))
print(f"Autocorrelation: {ac:.3f}")  # Likely negative
```

---

## Part 4: Correlation Between Assets

### Definition

**Correlation** = how two assets move together:

```python
from scipy import stats

# Stock A vs Stock B returns
ret_a = np.array([0.01, -0.005, 0.02, -0.01])
ret_b = np.array([0.008, -0.006, 0.018, -0.009])

correlation = np.corrcoef(ret_a, ret_b)[0, 1]
print(f"Correlation: {correlation:.3f}")

# Interpretation:
# +1: Perfect positive (move together)
#  0: No relationship
# -1: Perfect negative (move opposite)

# Pairs trading uses high-correlation stocks
# If correlation temporarily breaks, profit from reversion
```

### Correlation Changes Over Time

```python
import pandas as pd

# Rolling correlation (dynamic, not static)
rolling_corr = ret_a.rolling(window=50).corr(ret_b)

# During normal times: correlation = 0.8
# During market stress: correlation → 1.0 (everything falls together)

print(f"Normal correlation: {rolling_corr.mean():.3f}")
print(f"Max correlation (stress): {rolling_corr.max():.3f}")
```

**Key insight:** Pairs trading breaks during crises when all correlations spike to 1.

---

## Part 5: Stationarity & Mean Reversion

### What Is Stationarity?

A time series is **stationary** if its statistical properties don't change over time:
- Mean is constant
- Variance is constant
- Autocovariance is constant

```python
# Stationary (good for mean-reversion trading):
stationary_ts = np.random.normal(100, 1, 1000)  # Mean ~100, std ~1, forever

# Non-stationary (price goes up forever):
random_walk = np.cumsum(np.random.normal(0, 1, 1000))  # Wanders
```

### Augmented Dickey-Fuller (ADF) Test

```python
from statsmodels.tsa.stattools import adfuller

def test_stationarity(ts):
    adf_stat, p_value, _, _, _ = adfuller(ts)
    if p_value < 0.05:
        print("Series is likely STATIONARY ✓")
    else:
        print("Series is likely NON-STATIONARY ✗")
    print(f"p-value: {p_value:.4f}")

# Prices are non-stationary (random walk)
prices = np.cumsum(np.random.normal(0, 0.01, 1000)) + 150
test_stationarity(prices)

# Returns are (mostly) stationary
returns = np.diff(prices) / prices[:-1]
test_stationarity(returns)
```

### Why It Matters for Strategies

- **Mean-reversion strategies** need stationarity (profit from reversions to mean)
- **Momentum strategies** work on non-stationary trends
- Most trading signals assume stationarity of returns

---

## Part 6: Sharpe Ratio & Risk-Adjusted Returns

### Formula

$$\text{Sharpe} = \frac{\mu_r - r_f}{\sigma_r}$$

where:
- $\mu_r$ = mean return
- $r_f$ = risk-free rate (e.g., Treasury yield)
- $\sigma_r$ = std dev of returns

```python
import numpy as np

def sharpe_ratio(returns, risk_free_rate=0.02/252):
    """Calculate Sharpe ratio (daily)."""
    excess_return = np.mean(returns) - risk_free_rate
    return excess_return / np.std(returns) * np.sqrt(252)  # Annualized

# Example
daily_returns = np.random.normal(0.0005, 0.01, 252)
sharpe = sharpe_ratio(daily_returns)
print(f"Sharpe ratio: {sharpe:.2f}")

# Benchmark:
# < 1.0: Decent
# 1.0–2.0: Good
# > 2.0: Excellent (rare)
```

### Maximum Sharpe Ratio Portfolio

For multiple assets, find weights that maximize Sharpe:

```python
from scipy.optimize import minimize

def portfolio_sharpe(weights, returns, cov_matrix, risk_free_rate):
    portfolio_return = np.sum(returns * weights)
    portfolio_std = np.sqrt(weights @ cov_matrix @ weights)
    return -(portfolio_return - risk_free_rate) / portfolio_std

# Optimize weights
returns = np.array([0.10, 0.12])  # Expected returns
cov_matrix = np.array([[0.04, 0.01], [0.01, 0.05]])

result = minimize(
    portfolio_sharpe,
    x0=np.array([0.5, 0.5]),
    args=(returns, cov_matrix, 0.02),
    constraints={'type': 'eq', 'fun': lambda x: np.sum(x) - 1}
)

optimal_weights = result.x
print(f"Optimal weights: {optimal_weights}")
```

---

## Part 7: Value at Risk (VaR)

### Definition

**VaR** = maximum expected loss at a given confidence level:

```
"95% VaR = $10,000" means:
In 95% of days, losses don't exceed $10K.
In 5% of days (1 in 20), losses can exceed $10K.
```

### Parametric VaR (Normal Distribution)

```python
from scipy import stats

def var_parametric(position_size, mean_return, volatility, confidence=0.95):
    """Assume returns are normally distributed."""
    z_score = stats.norm.ppf(confidence)
    var = position_size * (mean_return - z_score * volatility)
    return abs(var)

# Example
position = 1e6  # $1M portfolio
daily_mean = 0.0005  # 0.05%
daily_vol = 0.01  # 1%

var_95 = var_parametric(position, daily_mean, daily_vol)
print(f"95% VaR: ${var_95:,.0f}")
# → On a bad day (1 in 20), lose ~$15,000
```

### Historical VaR (Non-parametric)

```python
def var_historical(returns, confidence=0.95):
    """Use actual historical returns."""
    return np.percentile(returns, (1 - confidence) * 100)

# Example
historical_returns = np.random.normal(0.0005, 0.01, 1000)  # 1000 days
var_95 = var_historical(historical_returns, 0.95)
print(f"95% VaR: {abs(var_95):.3%}")
```

**Parametric vs. Historical:**
- Parametric: Faster, but assumes normal distribution
- Historical: More realistic, but needs enough data

---

## Part 8: Backtesting Metrics

### Core Metrics

```python
import numpy as np

def backtest_metrics(returns, risk_free_rate=0.02/252):
    """Calculate key backtest metrics."""
    
    # Cumulative return
    cumulative = np.prod(1 + returns) - 1
    
    # Annual return
    days = len(returns)
    annual_return = (1 + cumulative) ** (252 / days) - 1
    
    # Annual volatility
    annual_vol = np.std(returns) * np.sqrt(252)
    
    # Sharpe ratio
    excess_return = np.mean(returns) - risk_free_rate
    sharpe = excess_return / np.std(returns) * np.sqrt(252)
    
    # Maximum drawdown
    cumulative_returns = np.cumprod(1 + returns)
    running_max = np.maximum.accumulate(cumulative_returns)
    max_dd = np.min((cumulative_returns - running_max) / running_max)
    
    # Win rate
    wins = np.sum(returns > 0)
    win_rate = wins / len(returns) if len(returns) > 0 else 0
    
    return {
        'cumulative_return': cumulative,
        'annual_return': annual_return,
        'annual_vol': annual_vol,
        'sharpe': sharpe,
        'max_drawdown': max_dd,
        'win_rate': win_rate,
    }

# Example
returns = np.random.normal(0.001, 0.01, 252)
metrics = backtest_metrics(returns)
print(f"Sharpe: {metrics['sharpe']:.2f}")
print(f"Annual return: {metrics['annual_return']:.2%}")
print(f"Max drawdown: {metrics['max_drawdown']:.2%}")
```

---

## Part 9: Key Takeaways

### ✅ Core Concepts
1. **Returns scale better than prices** (use pct change or log returns)
2. **Volatility = √time** (not linear)
3. **Autocorrelation reveals mean reversion vs. momentum** (HFT exploits negative AC)
4. **Correlation breaks during crises** (diversification fails when you need it)
5. **Sharpe ratio is reward-to-risk** (better than just return %)
6. **VaR quantifies tail risk** (but can be misleading)

### ❌ Common Mistakes
1. ~~Assuming returns are normal~~ (Tails are fatter than normal)
2. ~~Ignoring autocorrelation~~ (Especially at high frequencies)
3. ~~Trust backtest Sharpe ratios~~ (Add 30–50% slippage)
4. ~~Diversification always works~~ (Correlations spike in crises)
5. ~~Using arithmetic returns~~ (Use log or percentage)

---

## Practice Exercise: Analyze Stock Returns

```python
import pandas as pd
import numpy as np
from statsmodels.tsa.stattools import adfuller
from scipy import stats

# Simulate stock returns (daily)
np.random.seed(42)
returns = np.random.normal(0.0005, 0.015, 252)

# 1. Calculate metrics
mean_ret = np.mean(returns)
vol = np.std(returns)
annual_vol = vol * np.sqrt(252)
sharpe = (mean_ret * 252 - 0.02) / (vol * np.sqrt(252))

print(f"Daily return: {mean_ret:.4%}")
print(f"Daily vol: {vol:.2%}")
print(f"Annual vol: {annual_vol:.2%}")
print(f"Sharpe: {sharpe:.2f}")

# 2. Test for mean reversion
ac1 = pd.Series(returns).autocorr(lag=1)
print(f"Autocorrelation (lag 1): {ac1:.3f}")

# 3. Test stationarity
adf_stat, p_val, _, _, _ = adfuller(returns)
print(f"ADF test p-value: {p_val:.4f}")
if p_val < 0.05:
    print("✓ Returns are stationary")
else:
    print("✗ Returns are not stationary")

# 4. VaR
var_95 = np.percentile(returns, 5)
cvar_95 = returns[returns <= var_95].mean()
print(f"95% VaR (daily): {var_95:.2%}")
print(f"95% CVaR (daily): {cvar_95:.2%}")
```

---

## Next Steps

✅ Understand time series statistics
✅ Know volatility scales with √time
✅ Recognize autocorrelation = mean reversion signal
✅ Calculate Sharpe ratio and VaR

**Next:** [04_trading_strategies.md](04_trading_strategies.md)

---

## References

- **Campbell, Lo, MacKinlay (1997):** The Econometrics of Financial Markets
- **Tsay (2005):** Analysis of Financial Time Series (Ch. 1–2)
- **StatQuest:** https://www.youtube.com/@statquest (YouTube channel)

*Now let's put statistics to work in actual trading strategies...*
