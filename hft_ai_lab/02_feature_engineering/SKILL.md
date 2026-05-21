---
name: Feature Engineering for HFT
description: SKILL — Extract predictive features from tick and LOB data
module: 02_feature_engineering
---

# ⚙️ SKILL — Feature Engineering for HFT

## Overview
Features are the bridge between **raw market data** and **predictive models**. This module transforms tick-by-tick quotes, trades, and order book snapshots into numerical signals that capture market microstructure.

## Design Patterns

### Feature Interface
All features should return **normalized values** (typically 0–1 or z-scored). This keeps ML models stable.

```python
from abc import ABC, abstractmethod
import numpy as np

class Feature(ABC):
    """Base class for all LOB/tick features."""
    
    @abstractmethod
    def compute(self, bid: float, ask: float, bid_size: float, 
                ask_size: float, last_trade: float, volume: float) -> float:
        """Compute feature value.
        
        Returns:
            Normalized feature (prefer 0-1 range or z-scored)
        """
        pass
```

### Stateless vs. Stateful

- **Stateless:** Depends only on current snapshot (e.g., spread)
- **Stateful:** Requires history (e.g., realized volatility, momentum)

Prefer stateless when possible (easier to parallelize, backtest). Use stateful for time-series features (volatility, autocorrelation).

---

## Feature Categories

### 1. Order Book Features

**Queue Imbalance (Depth-Weighted)**
```
imbalance = (bid_size - ask_size) / (bid_size + ask_size)
Range: [-1, 1]  where +1 = strong buy pressure
```
**Predictive power:** ⭐⭐⭐⭐⭐ (top predictor for next-tick direction)

**Depth Ratio (Top N Levels)**
```
depth_ratio = sum(bid_sizes[0:N]) / sum(ask_sizes[0:N])
```

**Spread Features**
- Absolute spread: `ask - bid`
- Percentage spread: `(ask - bid) / mid_price`
- Log spread: `log(ask / bid)`

**Microprice**
```
microprice = (bid * ask_size + ask * bid_size) / (bid_size + ask_size)
```
Weighted midpoint; more stable predictor than simple mid-price.

### 2. OHLCV Features

Work on aggregated bars (1 sec, 100 ms, etc.), not tick-by-tick.

**VWAP (Volume-Weighted Average Price)**
```
VWAP = Σ(price × volume) / Σ(volume)
```

**Price Velocity**
```
velocity = (close[t] - close[t-1]) / time_delta
```

**Realized Volatility**
```
σ_realized = sqrt(Σ(return²) / N)
```
More robust than close-to-close volatility.

**Bipower Variation**
```
BV = π/2 * Σ(|return[t]| × |return[t-1]|)
```
Robust to jumps; use for gap-aware vol estimation.

### 3. Microstructure Features

**Effective Spread**
```
eff_spread = 2 × median(|trade_price - mid_price|)
```

**Kyle's Lambda**
```
λ = Δmid_price / order_imbalance
```
Estimated via rolling regression.

**Amihud Illiquidity Ratio**
```
ILLIQ = mean(|return| / volume)
Higher = less liquid
```

**Roll Spread Estimator**
```
S = 2 × sqrt(-cov(Δp[t], Δp[t-1]))
```
Useful when bid-ask data unavailable.

### 4. Technical Indicators (HFT Context)

**RSI (Relative Strength Index)**
```
RSI = 100 - 100/(1 + RS)  where RS = avg_gain / avg_loss
```
On 1–5 sec bars; oversold/overbought signals.

**Bollinger Bands**
```
Upper = mid + 2×σ
Lower = mid - 2×σ
```
Reversion signal when price touches bands.

**MACD (Mean Absolute Convergence Divergence)**
```
MACD = EMA[12] - EMA[26]
Signal = EMA[9] of MACD
```

### 5. Volume Clock Features

Instead of time-based bars, aggregate by volume.

```python
def volume_bar(ticks: List[Tick], volume_target: float):
    """Create bars by cumulative volume, not time."""
    cumulative_vol = 0
    bars = []
    current_bar = None
    
    for tick in ticks:
        if current_bar is None:
            current_bar = {'open': tick.last, 'volume': 0}
        
        cumulative_vol += tick.volume
        current_bar['close'] = tick.last
        current_bar['volume'] += tick.volume
        
        if cumulative_vol >= volume_target:
            current_bar['high'] = max(current_bar['close'], current_bar['open'])
            current_bar['low'] = min(current_bar['close'], current_bar['open'])
            bars.append(current_bar)
            cumulative_vol = 0
            current_bar = None
    
    return bars
```

---

## Common Workflows

### 1. Adding a New Feature

```python
# 02_feature_engineering/new_feature.py
import numpy as np

class MyFeature:
    """Your new feature."""
    
    def __init__(self, lookback_period: int = 20):
        self.lookback = lookback_period
        self.history = []
    
    def compute(self, bid: float, ask: float, bid_size: float, 
                ask_size: float) -> float:
        """Compute normalized feature."""
        mid = (bid + ask) / 2.0
        imbalance = (bid_size - ask_size) / (bid_size + ask_size + 1e-9)
        
        self.history.append(imbalance)
        if len(self.history) > self.lookback:
            self.history.pop(0)
        
        # Normalize to 0-1
        min_val = min(self.history)
        max_val = max(self.history)
        if max_val == min_val:
            return 0.5
        return (imbalance - min_val) / (max_val - min_val)
```

### 2. Vectorized Feature Computation

For backtesting (all data available), vectorize with NumPy/Pandas:

```python
import pandas as pd

def compute_imbalance_vectorized(df: pd.DataFrame) -> pd.Series:
    """Vectorized (efficient) computation."""
    return (df['bid_size'] - df['ask_size']) / (df['bid_size'] + df['ask_size'] + 1e-9)
```

### 3. Feature Engineering Pipeline

```python
# In backtester or training:
from sklearn.preprocessing import StandardScaler

features_list = []
for tick in ticks:
    feat_dict = {
        'imbalance': compute_imbalance(tick),
        'spread': tick.ask - tick.bid,
        'rsi': compute_rsi(ticks[-14:]),  # Rolling RSI
        'volatility': compute_vol(ticks[-60:]),
    }
    features_list.append(feat_dict)

# Convert to DataFrame
features_df = pd.DataFrame(features_list)

# Normalize
scaler = StandardScaler()
features_scaled = scaler.fit_transform(features_df)
```

---

## Important Considerations

### ⏱️ Latency
- **Stateless features:** < 1 μs each
- **Rolling features (vol, RSI):** 10–100 μs depending on window size
- **Keep latency budgets in mind:** If backtesting 10 years of 1-sec data (316M records), 10 μs/feature = 3160 seconds compute time

### 📊 Data Quality
- Handle **NaNs** (missing quotes, gaps): forward-fill or skip
- Handle **outliers:** 1000x bid-ask spread = likely data error; filter
- Handle **stale data:** Verify quotes updated within 1 second

### 🔄 Look-Ahead Bias
- **Compute features only from data available at decision time**
- ❌ Don't use close[t+1] in a feature at time t
- ✅ Use rolling windows ending at time t

### ⚖️ Feature Scaling
- Always normalize features before ML models
- Different symbols have different volatility ranges (AAPL vs. penny stocks)
- Use **z-score** or **0-1 normalization** consistently

---

## Benchmarking & Profiling

```python
import time
import numpy as np

# Benchmark feature computation
n_ticks = 1000000
ticks = [generate_random_tick() for _ in range(n_ticks)]

start = time.perf_counter_ns()
for tick in ticks:
    imbalance = compute_imbalance(tick)
elapsed_ns = time.perf_counter_ns() - start

print(f"Time per tick: {elapsed_ns / n_ticks:.2f} ns = {elapsed_ns / n_ticks / 1000:.2f} μs")
```

---

## References

- **Aldridge (2013):** High-Frequency Trading (feature chapters)
- **De Prado (2018):** Advances in Financial Machine Learning (ch. 4: Features)
- **Gould et al. (2013):** Limit Order Books (microstructure features)
