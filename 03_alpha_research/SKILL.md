---
name: Alpha Research & Signal Development
description: SKILL — Develop and validate trading signals (pairs, momentum, ML)
module: 03_alpha_research
---

# 🧪 SKILL — Alpha Research & Signal Development

## Overview
Alpha research is where you **generate and validate trading signal hypotheses**. It bridges features (module 02) and backtesting (module 04). Signals must be:
- **Statistically significant** (robust across train/test splits)
- **Economically meaningful** (outperformance > transaction costs)
- **Implementable** (computable in real-time with acceptable latency)

## Signal Framework

### Definition
A signal is a function that produces:
1. **Direction:** -1 (sell), 0 (neutral), +1 (buy)
2. **Confidence:** 0–1 score indicating belief strength
3. **Timestamp:** Exact time signal was generated (ns precision)
4. **Reasoning:** Interpretable explanation

```python
from dataclasses import dataclass
from enum import Enum

class SignalDirection(Enum):
    SELL = -1
    NEUTRAL = 0
    BUY = 1

@dataclass
class Signal:
    direction: SignalDirection  # -1, 0, +1
    confidence: float           # [0, 1]
    ts_ns: int                  # Nanosecond timestamp
    reason: str                 # e.g., "Queue imbalance > 0.7, RSI oversold"
    
    def __post_init__(self):
        assert 0 <= self.confidence <= 1
```

---

## Sub-Module: Pairs Trading (Statistical Arbitrage)

### Concept
Find **two cointegrated assets** (long-term equilibrium relationship) and trade deviations.

### Methods

#### 1. Engle-Granger Cointegration Test
```python
from statsmodels.tsa.vector_ar.vecm import coint_johansen, ols

def test_cointegration(series1, series2):
    """Test if two series are cointegrated."""
    # OLS: y = α + β*x + ε
    regression = ols(series2, series1)
    residuals = regression.resid
    
    # ADF test on residuals
    from statsmodels.tsa.stattools import adfuller
    adf_stat, p_value, _, _, _ = adfulter(residuals)
    
    return p_value < 0.05  # Cointegrated if residuals I(0)
```

#### 2. Kalman Filter for Dynamic Hedge Ratio
```
State equation: β[t] = β[t-1] + w[t]
Measurement: y[t] = β[t] * x[t] + v[t]
```
Allows hedge ratio to vary over time (vs. static OLS).

#### 3. Mean-Reversion Entry/Exit
```
z-score = (spread - mean_spread) / std_spread
Entry:   z-score > +2 (overbought) or < -2 (oversold)
Exit:    z-score crosses 0 or exceeds max loss
```

### Example: Pairs Signal
```python
class PairsSignal:
    def __init__(self, symbol1: str, symbol2: str, hedge_beta: float = 1.0):
        self.sym1 = symbol1
        self.sym2 = symbol2
        self.beta = hedge_beta
        self.spread_history = []
    
    def generate(self, price1: float, price2: float) -> Signal:
        # Construct spread: residual from hedge
        spread = price1 - self.beta * price2
        self.spread_history.append(spread)
        
        # Z-score normalization
        mean_spread = np.mean(self.spread_history[-252:])
        std_spread = np.std(self.spread_history[-252:])
        z_score = (spread - mean_spread) / (std_spread + 1e-9)
        
        # Signal generation
        if z_score > 2.0:
            direction = SignalDirection.SELL
            confidence = min(abs(z_score) / 3.0, 1.0)
        elif z_score < -2.0:
            direction = SignalDirection.BUY
            confidence = min(abs(z_score) / 3.0, 1.0)
        else:
            direction = SignalDirection.NEUTRAL
            confidence = 0.0
        
        return Signal(
            direction=direction,
            confidence=confidence,
            ts_ns=time.time_ns(),
            reason=f"Spread z-score: {z_score:.2f}"
        )
```

---

## Sub-Module: Momentum (Short-Horizon)

### Concept
**Trend following** at millisecond-to-second frequencies. Exploit order flow imbalance not yet reflected in price.

### Methods

#### 1. Queue Imbalance Momentum
```python
class QueueImbalanceMomentum:
    def __init__(self, threshold: float = 0.6):
        self.threshold = threshold
    
    def generate(self, bid_size: float, ask_size: float) -> Signal:
        imbalance = (bid_size - ask_size) / (bid_size + ask_size + 1e-9)
        
        if imbalance > self.threshold:
            # More buyers than sellers → expect uptick
            return Signal(
                direction=SignalDirection.BUY,
                confidence=abs(imbalance),
                ts_ns=time.time_ns(),
                reason=f"Queue imbalance: {imbalance:.2f}"
            )
        elif imbalance < -self.threshold:
            return Signal(SignalDirection.SELL, abs(imbalance), ...)
        else:
            return Signal(SignalDirection.NEUTRAL, 0.0, ...)
```

#### 2. Cross-Sectional Momentum
If trading multiple symbols, identify relative winners/losers:
```python
momentum = (returns[t] - returns_mean) / returns_std
Long top quintile, short bottom quintile
```

#### 3. Mean Reversion (Anti-Momentum)
On short timescales (< 1 sec), expect reversions:
```
Δprice[t] = -α × Δprice[t-1] + noise
```
After a sharp up tick, expect slight pullback.

---

## Sub-Module: ML Signals

### Concept
Train supervised models on features → predict next-tick direction.

### XGBoost on LOB Snapshots
```python
from xgboost import XGBClassifier
import numpy as np

class XGBoostLOBSignal:
    def __init__(self, lookback: int = 100):
        self.lookback = lookback
        self.model = XGBClassifier(n_estimators=100, max_depth=5)
        self.feature_history = []
        self.label_history = []
        self.trained = False
    
    def collect_data(self, features: np.ndarray, label: int):
        """Collect training data."""
        self.feature_history.append(features)
        self.label_history.append(label)
    
    def train(self):
        """Train model on collected data."""
        X = np.array(self.feature_history[-10000:])  # Last 10k samples
        y = np.array(self.label_history[-10000:])
        self.model.fit(X, y)
        self.trained = True
    
    def generate(self, features: np.ndarray) -> Signal:
        if not self.trained:
            return Signal(SignalDirection.NEUTRAL, 0.0, ...)
        
        # Predict
        pred_prob = self.model.predict_proba(features.reshape(1, -1))[0]
        pred_class = np.argmax(pred_prob)  # 0=down, 1=neutral, 2=up
        confidence = pred_prob[pred_class]
        
        direction_map = {0: SignalDirection.SELL, 1: SignalDirection.NEUTRAL, 2: SignalDirection.BUY}
        return Signal(
            direction=direction_map[pred_class],
            confidence=confidence,
            ts_ns=time.time_ns(),
            reason=f"XGBoost prediction: class {pred_class}, conf {confidence:.2f}"
        )
```

### LSTM on Tick Sequences
```python
import torch
import torch.nn as nn

class LSTMTickSignal(nn.Module):
    def __init__(self, input_size: int = 10, hidden_size: int = 64, seq_len: int = 20):
        super().__init__()
        self.lstm = nn.LSTM(input_size, hidden_size, num_layers=2, batch_first=True)
        self.fc = nn.Linear(hidden_size, 3)  # 3 classes: down, neutral, up
        self.seq_len = seq_len
        self.tick_buffer = []
    
    def forward(self, x):
        """x shape: (batch, seq_len, input_size)"""
        _, (h_n, _) = self.lstm(x)
        out = self.fc(h_n[-1])  # Use last LSTM hidden state
        return torch.softmax(out, dim=1)
    
    def generate(self, tick: np.ndarray) -> Signal:
        self.tick_buffer.append(tick)
        if len(self.tick_buffer) > self.seq_len:
            self.tick_buffer.pop(0)
        
        if len(self.tick_buffer) < self.seq_len:
            return Signal(SignalDirection.NEUTRAL, 0.0, ...)
        
        X = torch.tensor(self.tick_buffer, dtype=torch.float32).unsqueeze(0)
        with torch.no_grad():
            pred_prob = self.forward(X)[0].numpy()
        
        pred_class = np.argmax(pred_prob)
        direction_map = {0: SignalDirection.SELL, 1: SignalDirection.NEUTRAL, 2: SignalDirection.BUY}
        return Signal(direction_map[pred_class], float(pred_prob[pred_class]), ...)
```

---

## Signal Validation Workflow

### 1. In-Sample Performance
```python
# Train on first 60% of data
# Check: Sharpe, Sortino, max drawdown, hit rate
```

### 2. Walk-Forward Analysis
```
for period in sliding_windows:
    train_data = data[period-252:period]
    test_data = data[period:period+21]
    
    signal.train(train_data)
    performance = backtest(signal, test_data)
    
    results.append(performance)

avg_sharpe = np.mean([p.sharpe for p in results])
```

### 3. Out-of-Sample Testing
```python
# Final 20% of data, never seen during dev
# If OOS Sharpe > 1.0, signal is worth deploying
```

### 4. Parameter Sensitivity
```python
# Test signal robustness across hyperparameter ranges
for threshold in [0.5, 0.6, 0.7, 0.8]:
    sharpe = backtest_signal(threshold)
    print(f"Threshold {threshold}: Sharpe {sharpe:.2f}")

# If Sharpe varies wildly, signal is fragile
```

---

## Important Design Principles

✅ **DO:**
- Validate on **unseen data** (proper train/test split)
- Account for **transaction costs** in P&L
- Document signal **alpha decay** over time
- Use **ensemble signals** (combine multiple strategies)
- Monitor **real-time signal staleness** (if data delayed, signal invalid)

❌ **DON'T:**
- Use future data in feature engineering
- Backtest only on cherry-picked periods
- Ignore survivor bias in historical data
- Assume signal static over years (retrain regularly)
- Deploy without live paper-trading validation

---

## References

- **Avellaneda & Stoikov (2008):** High-frequency limit order book models
- **Cartea, Jaimungal (2015):** Algorithmic trading with stochastic control
- **De Prado (2018):** Advances in Financial Machine Learning (ch. 6-9)
