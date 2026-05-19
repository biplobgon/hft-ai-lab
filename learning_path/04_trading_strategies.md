# 04 — Trading Strategies: Signals & Ideas

Understand how trading strategies work. This module takes **3–4 hours**.

---

## Part 1: Strategy Components

Every strategy has 3 core components:

### 1. Signal (When to trade?)
```python
# Signal: Buy when queue imbalance is positive
imbalance = (bid_qty - ask_qty) / (bid_qty + ask_qty)
signal = 1 if imbalance > 0.1 else (0 if imbalance > -0.1 else -1)
# signal = +1 (buy), 0 (hold), -1 (sell)
```

### 2. Sizing (How much to trade?)
```python
# Size: Risk-based
max_loss = 100  # Max $100 loss per trade
volatility = 0.015  # 1.5% daily vol
position_size = max_loss / volatility
# Risk same amount regardless of volatility
```

### 3. Exit (When to close?)
```python
# Exit 1: Profit target
entry_price = 150.00
target_profit_pct = 0.005  # 0.5%
exit_price = entry_price * (1 + target_profit_pct)

# Exit 2: Stop-loss
stop_loss_pct = 0.010  # 1%
stop_price = entry_price * (1 - stop_loss_pct)

# Exit 3: Time-based
position_age = current_time - entry_time
if position_age > 60_000_000_000:  # 60 seconds in nanoseconds
    close_position()
```

---

## Part 2: Strategy Types

### Mean Reversion

**Idea:** Prices bounce around a mean. When far from mean, revert back.

```python
# Implementation: Buy if price is low, sell if price is high

def mean_reversion_signal(price, moving_average, std_dev):
    z_score = (price - moving_average) / std_dev
    
    if z_score < -2:  # Price 2 stds below average
        return 1  # BUY (expect bounce up)
    elif z_score > 2:  # Price 2 stds above average
        return -1  # SELL (expect drop down)
    else:
        return 0  # HOLD

# Data
prices = [150.0, 150.5, 149.8, 151.0, 148.0]
ma = np.mean(prices)  # ≈ 149.9
std = np.std(prices)  # ≈ 0.93
current_price = 148.0

signal = mean_reversion_signal(current_price, ma, std)
print(f"Signal: {signal}")  # Likely -2 (strong buy signal)
```

**Pros:** Simple, mathematically clean
**Cons:** Breaks during strong trends

**Best used:** Non-trending markets (sideways consolidation)

---

### Momentum

**Idea:** Prices have inertia. Up trends continue, down trends continue.

```python
# Implementation: Follow the direction of recent price moves

def momentum_signal(prices, lookback=5):
    """If recent prices are up, expect continued up."""
    recent_return = (prices[-1] - prices[-lookback]) / prices[-lookback]
    
    if recent_return > 0.01:  # Up 1% recently
        return 1  # BUY
    elif recent_return < -0.01:  # Down 1% recently
        return -1  # SELL
    else:
        return 0  # HOLD

# Data
prices = np.array([150.0, 150.5, 151.0, 151.5, 151.8])
signal = momentum_signal(prices)
print(f"Signal: {signal}")  # Likely +1 (bullish)
```

**Pros:** Rides large price moves
**Cons:** Whipsaws when momentum fades

**Best used:** Trending markets, especially after major news

---

### Pairs Trading (Cointegration)

**Idea:** Two related stocks should move together. When they diverge, profit from convergence.

```python
# Stock A and Stock B are correlated (e.g., Apple vs. Microsoft)
# Normal: A and B move together
# Signal: If A outperforms B significantly, expect B to catch up

# Mechanism: Short overperformer, long underperformer
# Profit when they reconverge

price_a = [100, 101, 102, 103]
price_b = [50, 51, 51.5, 52]  # B lagging

# Calculate spread (A - B normalized)
spread = price_a[-1] - price_b[-1]
mean_spread = np.mean(np.array(price_a) - np.array(price_b))
std_spread = np.std(np.array(price_a) - np.array(price_b))

# Z-score of spread
z_score = (spread - mean_spread) / std_spread

if z_score > 2:  # Spread abnormally wide
    signal = [-1, 1]  # SHORT A, LONG B (bet on convergence)
elif z_score < -2:  # Spread abnormally narrow
    signal = [1, -1]  # LONG A, SHORT B
else:
    signal = [0, 0]  # HOLD both

print(f"Pairs signal: {signal}")
```

**Pros:** Market-neutral (profits regardless of direction)
**Cons:** Spread can widen further; correlation breaks in crises

**Best used:** Stable market conditions, correlated instruments

---

### Arbitrage

**Idea:** Same asset trading at different prices. Profit from the difference.

```python
# Example: Same stock on NYSE and CBOE (shouldn't happen, but does milliseconds)

price_nyse = 150.00
price_cboe = 150.01
transaction_cost = 0.005  # 0.5 cents

# Arbitrage opportunity
if price_cboe > price_nyse + transaction_cost:
    # Buy on NYSE, sell on CBOE
    profit = price_cboe - price_nyse - transaction_cost
    print(f"Arbitrage profit: ${profit * 100:.2f} per 100 shares")
else:
    # No arbitrage (profit erased by costs)
    print("No arbitrage")
```

**Pros:** Risk-free (matching positions)
**Cons:** Rare, requires ultra-low latency and execution costs

**Best used:** HFT strategies, derivatives/cash basis trading

---

## Part 3: Queue Imbalance Strategy (The HFT Classic)

### Signal Definition

```python
def queue_imbalance_signal(bid_qty, ask_qty, threshold=0.2):
    """
    Queue imbalance predicts next-tick direction at 55-60% accuracy.
    
    Positive imbalance (more buyers) → Price likely UP
    Negative imbalance (more sellers) → Price likely DOWN
    """
    imbalance = (bid_qty - ask_qty) / (bid_qty + ask_qty + 1e-9)
    
    if imbalance > threshold:
        return 1  # BUY signal
    elif imbalance < -threshold:
        return -1  # SELL signal
    else:
        return 0  # NEUTRAL

# Data
bid_qty, ask_qty = 1000, 600
signal = queue_imbalance_signal(bid_qty, ask_qty)
print(f"Signal: {signal}")  # +1 (buy)
```

### Why It Works

1. **More bids = More patient buyers**
   → Sellers forced to accept lower prices as buyers disappear
   → Price rises as sellers' ask prices increase

2. **More asks = More patient sellers**
   → Buyers forced to offer higher prices as sellers persist
   → Price falls as buyers' bid prices decrease

### Example Trade Flow

```
Time  | Imbalance | Price
1     | +0.25     | 150.00  (positive, expect UP)
2     | +0.22     | 150.01  ↑ +1 bp
3     | +0.15     | 150.02  ↑ +1 bp
4     | -0.05     | 150.03  ↑ (buyers exhausted, revert)
5     | -0.30     | 150.02  ↓ -1 bp (sellers dominating now)
```

### Backtest Example

```python
import numpy as np

def backtest_qi_strategy():
    # Simulate market data
    n = 1000
    imbalances = np.random.uniform(-1, 1, n)
    # Price follows imbalance (with noise)
    prices = 150 + np.cumsum(imbalances * 0.005 + np.random.normal(0, 0.002, n))
    
    # Apply strategy
    signals = np.sign(imbalances)
    returns = np.diff(prices) / prices[:-1]  # Realized returns
    
    # Match signals to next returns (signal generated, capture next move)
    strategy_returns = signals[:-1] * returns
    
    # Performance
    total_return = np.sum(strategy_returns)
    win_rate = np.sum(strategy_returns > 0) / len(strategy_returns)
    sharpe = np.mean(strategy_returns) / np.std(strategy_returns) * np.sqrt(252)
    
    print(f"Total return: {total_return:.3%}")
    print(f"Win rate: {win_rate:.1%}")
    print(f"Sharpe: {sharpe:.2f}")

backtest_qi_strategy()
```

---

## Part 4: Strategy Evaluation

### Backtesting Checklist

Before believing backtest results:

```python
# ✓ Walk-forward validation (not just in-sample)
train_period = prices[:252]  # First year
test_period = prices[252:273]  # Next 21 days
# Train signals on first year, test on next

# ✓ Out-of-sample data
# Never optimize on test data

# ✓ Realistic costs
# Include spread, commission, market impact

# ✓ Slippage
# Assume 30-50% worse execution than backtest

# ✓ No look-ahead bias
# Only use data available at trade time

# ✗ Common mistakes:
# - Optimized too much (curve fitting)
# - Used future data
# - Ignored costs
# - Tested only bull markets
```

### Performance Metrics for Strategies

```python
def strategy_evaluation(returns):
    """Evaluate strategy quality."""
    
    annual_return = np.mean(returns) * 252
    annual_vol = np.std(returns) * np.sqrt(252)
    sharpe = (annual_return - 0.02) / annual_vol
    
    cumulative = np.cumprod(1 + returns)
    max_dd = np.min((cumulative - np.maximum.accumulate(cumulative)) / 
                     np.maximum.accumulate(cumulative))
    calmar = annual_return / abs(max_dd) if max_dd != 0 else 0
    
    # Consistency metrics
    positive_years = np.sum(np.diff(cumulative) > 0)
    win_rate = positive_years / len(returns)
    
    return {
        'annual_return': annual_return,
        'annual_vol': annual_vol,
        'sharpe': sharpe,
        'max_drawdown': max_dd,
        'calmar': calmar,
        'win_rate': win_rate,
    }

# Example: Strategy with 60% win rate
np.random.seed(42)
returns = np.where(np.random.rand(252) < 0.6, 0.001, -0.0008)
metrics = strategy_evaluation(returns)
print(f"Sharpe: {metrics['sharpe']:.2f}")
print(f"Win rate: {metrics['win_rate']:.1%}")
```

---

## Part 5: Portfolio Combination

### Why Combine Strategies?

```
Single strategy risks:
- Breaks during certain market regimes
- Inherently correlated with others
- High drawdowns

Combined strategies:
- Hedge each other's drawdowns
- Diversify across signals
- Smoother equity curve
```

### Combining Multiple Signals

```python
def combined_strategy(qi_signal, momentum_signal, pairs_signal):
    """
    Combine multiple signals via voting or weighting.
    """
    # Simple voting
    votes = qi_signal + momentum_signal + pairs_signal
    
    if votes >= 2:  # 2+ signals agree
        return 1  # BUY
    elif votes <= -2:  # 2+ signals agree
        return -1  # SELL
    else:
        return 0  # HOLD
    
    # More sophisticated: weighted by Sharpe ratio
    weights = np.array([2.0, 1.5, 1.0])  # Sharpe ratios
    weighted_signal = (qi_signal * weights[0] + 
                       momentum_signal * weights[1] + 
                       pairs_signal * weights[2]) / np.sum(weights)
    return np.sign(weighted_signal)
```

---

## Part 6: Key Takeaways

### ✅ Core Concepts
1. **Signals capture edge** (queue imbalance predicts direction)
2. **Size controls risk** (proportion to volatility, not fixed)
3. **Exits are critical** (profit targets or time-based stops)
4. **Backtest rigorously** (walk-forward, OOS, realistic costs)
5. **Combine strategies** (hedge drawdowns, smoother returns)

### ❌ Common Mistakes
1. ~~Belief in backtest results~~ (Add 50% slippage, assume overfitting)
2. ~~Single strategy bet~~ (Crashes in adverse regimes)
3. ~~Fixed sizing~~ (Risk should scale with volatility)
4. ~~Ignoring transaction costs~~ (They dominate returns at scale)
5. ~~Over-optimization~~ (Works in-sample, fails out-of-sample)

---

## Practice Exercise: Build Simple Strategy

```python
import numpy as np

class SimpleStrategy:
    def __init__(self, lookback=5, threshold=0.15):
        self.lookback = lookback
        self.threshold = threshold
        self.prices = []
    
    def get_signal(self, new_price, imbalance):
        self.prices.append(new_price)
        if len(self.prices) < self.lookback:
            return 0
        
        # Momentum signal
        price_move = (self.prices[-1] - self.prices[-self.lookback]) / self.prices[-self.lookback]
        momentum_sig = 1 if price_move > 0.01 else (-1 if price_move < -0.01 else 0)
        
        # Imbalance signal
        imbalance_sig = 1 if imbalance > self.threshold else (-1 if imbalance < -self.threshold else 0)
        
        # Combined
        combined = (momentum_sig + imbalance_sig)
        return np.sign(combined) if combined != 0 else 0

# Test
strategy = SimpleStrategy()
for i in range(100):
    price = 150 + np.cumsum([np.random.normal(0, 0.01)])[0]
    imbalance = np.random.uniform(-0.5, 0.5)
    signal = strategy.get_signal(price, imbalance)
    if signal != 0:
        print(f"Trade {i}: Signal={signal}")
```

---

## Next Steps

✅ Understand signal, sizing, exit
✅ Know queue imbalance strategy (HFT foundation)
✅ Can evaluate backtest results critically
✅ Ready to design your own strategy

**Next:** [05_algorithm_design.md](05_algorithm_design.md)

---

## References

- **Cartea et al. (2015):** Ch. 3 (Trading Strategies)
- **Avellaneda & Lee (2010):** Statistical Arbitrage
- **De Prado (2018):** Ch. 3 (Signal Evaluation)

*Now let's design the system architecture to execute these strategies...*
