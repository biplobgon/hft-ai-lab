---
name: Event-Driven Backtesting
description: SKILL — Build realistic backtests with tick-by-tick replay, transaction costs, and walk-forward validation
module: 04_backtesting
---

# 🔙 SKILL — Event-Driven Backtesting

## Overview
Backtesting is your **ground truth** for signal validation. A broken backtest gives you false confidence. This module implements a production-grade engine that avoids look-ahead bias, handles realistic transaction costs, and provides rigorous performance metrics.

## Core Architecture

### Event Loop
```
Time t:
  ├─ MarketEvent (new tick arrives)
  ├─ → FeatureComputation (compute signal features from t-1 data)
  ├─ → SignalEvent (generate signal)
  ├─ → OrderEvent (place order if signal triggers)
  ├─ → ExecutionEvent (order fills at tick data price)
  └─ → PortfolioEvent (update P&L, holdings)
```

### Key Principle: No Look-Ahead Bias
- Features computed from data **available at time t-1**
- Orders placed on signal at time t
- Orders filled at execution price at time t (tick data)
- Never use data from time t+1 onwards

---

## Event Types

### MarketEvent
```python
@dataclass
class MarketEvent:
    ts_ns: int          # Exact nanosecond timestamp
    symbol: str
    bid: float
    ask: float
    bid_size: float
    ask_size: float
    last: float         # Last trade price
    volume: float       # Last trade volume
```

### SignalEvent
```python
@dataclass
class SignalEvent:
    ts_ns: int
    symbol: str
    direction: int      # -1, 0, +1
    confidence: float   # 0-1
    reason: str
```

### OrderEvent
```python
@dataclass
class OrderEvent:
    order_id: str
    ts_ns: int
    symbol: str
    side: str           # 'BUY' or 'SELL'
    qty: float
    order_type: str     # 'MARKET', 'LIMIT', 'VWAP'
    limit_price: float = None
    execution_algo: str = 'MARKET'  # TWAP, VWAP, etc.
```

### FillEvent
```python
@dataclass
class FillEvent:
    order_id: str
    ts_ns: int
    symbol: str
    qty: float
    fill_price: float
    commission: float
    side: str
```

---

## Data Handler

Load data efficiently for tick-by-tick replay.

```python
import pandas as pd
import pyarrow.parquet as pq

class DataHandler:
    def __init__(self, data_path: str, symbols: List[str]):
        """Load Parquet data (partitioned by date/symbol)."""
        self.data = {}
        for symbol in symbols:
            file_path = f"{data_path}/{symbol}.parquet"
            df = pd.read_parquet(file_path)
            df.sort_values('ts_ns', inplace=True)
            self.data[symbol] = df.values  # NumPy for speed
        
        self.indices = {s: 0 for s in symbols}
    
    def get_next_market_event(self, symbol: str) -> MarketEvent:
        """Get next tick for symbol."""
        idx = self.indices[symbol]
        if idx >= len(self.data[symbol]):
            return None
        
        tick = self.data[symbol][idx]
        self.indices[symbol] += 1
        
        return MarketEvent(
            ts_ns=int(tick[0]),
            symbol=symbol,
            bid=float(tick[1]),
            ask=float(tick[2]),
            bid_size=float(tick[3]),
            ask_size=float(tick[4]),
            last=float(tick[5]),
            volume=float(tick[6])
        )
```

---

## Transaction Cost Model

**Components:**
1. **Half-spread cost** (immediate market impact)
2. **Market impact** (permanent price movement from order flow)
3. **Exchange fees** (per-share or per-transaction)

### Simple Model
```python
class TransactionCostModel:
    def __init__(self, half_spread_bps: float = 0.5, 
                 market_impact_coef: float = 0.0001,
                 exchange_fee_bps: float = 0.1):
        self.half_spread = half_spread_bps / 10000
        self.market_impact = market_impact_coef
        self.exchange_fee = exchange_fee_bps / 10000
    
    def calculate_cost(self, symbol: str, qty: float, 
                      side: str, mid_price: float) -> float:
        """Total cost of executing order."""
        # Half-spread cost
        spread_cost = self.half_spread * mid_price * qty
        
        # Market impact (square-root model)
        # Δp = λ × sqrt(participation_rate)
        participation = qty / 1e6  # Assume 1M ADV
        impact_cost = self.market_impact * (qty ** 0.5) * mid_price
        
        # Exchange fee
        fee = self.exchange_fee * mid_price * qty
        
        total_bps = (spread_cost + impact_cost + fee) / (mid_price * qty) * 10000
        return total_bps
```

---

## Portfolio Tracking

```python
from typing import Dict

class Portfolio:
    def __init__(self, initial_capital: float = 1e6):
        self.capital = initial_capital
        self.positions: Dict[str, float] = {}  # symbol -> qty
        self.realized_pnl = 0.0
        self.unrealized_pnl = 0.0
        self.trade_history = []
        self.equity_curve = [initial_capital]
    
    def update_from_fill(self, fill: FillEvent):
        """Process filled order."""
        symbol = fill.symbol
        qty = fill.qty if fill.side == 'BUY' else -fill.qty
        cost = qty * fill.fill_price + fill.commission
        
        self.positions[symbol] = self.positions.get(symbol, 0) + qty
        self.capital -= cost
        
        # Record trade
        self.trade_history.append({
            'symbol': symbol,
            'qty': qty,
            'price': fill.fill_price,
            'commission': fill.commission,
            'ts_ns': fill.ts_ns
        })
    
    def update_prices(self, market_snapshot: Dict[str, float]):
        """Update unrealized P&L from current prices."""
        self.unrealized_pnl = 0.0
        for symbol, qty in self.positions.items():
            if qty != 0:
                self.unrealized_pnl += qty * market_snapshot[symbol]
    
    def get_total_equity(self) -> float:
        return self.capital + self.unrealized_pnl
    
    def record_equity(self):
        """Log equity for curve."""
        self.equity_curve.append(self.get_total_equity())
```

---

## Performance Metrics

```python
import numpy as np

class PerformanceMetrics:
    def __init__(self, returns: np.ndarray, positions: np.ndarray, 
                 trades: List[Dict]):
        self.returns = returns
        self.positions = positions
        self.trades = trades
    
    def sharpe_ratio(self, risk_free_rate: float = 0.02) -> float:
        """Annualized Sharpe ratio (assuming 252 trading days)."""
        excess_returns = self.returns - risk_free_rate / 252
        return np.sqrt(252) * np.mean(excess_returns) / np.std(excess_returns)
    
    def max_drawdown(self) -> float:
        """Maximum peak-to-trough drawdown."""
        cumulative = np.cumprod(1 + self.returns)
        running_max = np.maximum.accumulate(cumulative)
        drawdown = (cumulative - running_max) / running_max
        return np.min(drawdown)
    
    def calmar_ratio(self) -> float:
        """Annual return / max drawdown."""
        annual_return = np.mean(self.returns) * 252
        return annual_return / abs(self.max_drawdown())
    
    def hit_rate(self) -> float:
        """% of profitable trades."""
        profits = [t['pnl'] for t in self.trades]
        return sum(1 for p in profits if p > 0) / len(profits) if profits else 0
    
    def turnover(self) -> float:
        """Average position turnover per period."""
        return len(self.trades) / len(self.positions)
```

---

## Walk-Forward Validation

```python
def backtest_walk_forward(data: pd.DataFrame, 
                         signal_generator: Callable,
                         train_period: int = 252,
                         test_period: int = 21):
    """Walk-forward validation (proper train/test splits)."""
    
    results = []
    
    for t in range(train_period, len(data) - test_period, test_period):
        # Train on [t-252, t]
        train_data = data.iloc[t-train_period:t]
        signal_generator.train(train_data)
        
        # Test on [t, t+21]
        test_data = data.iloc[t:t+test_period]
        performance = backtest_period(signal_generator, test_data)
        
        results.append(performance)
    
    # Aggregate results
    avg_sharpe = np.mean([r.sharpe for r in results])
    avg_calmar = np.mean([r.calmar for r in results])
    
    return {
        'avg_sharpe': avg_sharpe,
        'avg_calmar': avg_calmar,
        'period_results': results
    }
```

---

## Common Backtest Pitfalls

❌ **Look-ahead bias** → Using future data in signal  
✅ Use only data available at decision time

❌ **Ignoring transaction costs** → Real trading costs 10–100x backtested P&L  
✅ Always include realistic spread + fees + market impact

❌ **Using close prices as fill price** → Actual fills worse than close  
✅ Use mid-price or ask (for buys) / bid (for sells)

❌ **No walk-forward validation** → Overfitting to train period  
✅ Validate on disjoint test periods

❌ **Infinite liquidity assumption** → Can't execute 100% of volume  
✅ Model participation rate limits, market impact

❌ **Using survivor-biased data** → Bankrupt stocks removed from history  
✅ Use data adjusted for delistings

---

## Benchmarking Real vs. Backtest

| Metric | Backtest | Real Trading | Gap |
|--------|----------|--------------|-----|
| Sharpe | 2.0 | 1.2 | Overfitting + slippage |
| Max Drawdown | 5% | 12% | Tail risk not captured |
| Hit Rate | 55% | 48% | Reverse selection (report only winners) |

**Rule of thumb:** Backtest Sharpe should be **> 2.0** before live trading (account for 30–50% degradation).

---

## References

- **De Prado (2018):** Advances in Financial Machine Learning (ch. 10-12)
- **Fabozzi et al. (2014):** Quantitative Equity Investing
- **Pardo (2008):** The Evaluation and Optimization of Trading Strategies
