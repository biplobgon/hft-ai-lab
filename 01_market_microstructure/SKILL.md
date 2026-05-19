---
name: Market Microstructure Analysis
description: SKILL — Understanding order book dynamics, market impact, and tick data analysis
module: 01_market_microstructure
---

# 📊 SKILL — Market Microstructure Analysis

## Overview
This module is about understanding and analyzing the **mechanics of financial markets** at the highest frequency. It bridges raw data (tick prices, order book snapshots) and actionable insights about market behavior.

## Core Concepts

### Order Book Structure
- **Level 1:** Best bid, best ask (BBO)
- **Level 2:** Multiple depth levels (typically 10–100 levels shown to retail)
- **Level 3 (Full book):** All resting orders (limit order book)

### Key Metrics You'll Work With

| Metric | Definition | Relevance |
|--------|-----------|-----------|
| **Bid-Ask Spread** | ask - bid | Liquidity cost; changes with vol/inventory |
| **Microspread** | bid/ask midpoint pricing | More stable than full spread |
| **Queue Imbalance** | (bid_size - ask_size) / (bid_size + ask_size) | Predictor of next-tick direction |
| **Depth Ratio** | bid_size[0:5] / ask_size[0:5] | Market sentiment (buy vs. sell pressure) |
| **Kyle's Lambda** | price_change / order_flow_imbalance | Measure of price impact per unit |
| **Effective Spread** | 2 * |trade_price - mid_price| | Real cost paid by market taker |
| **Roll Spread** | Estimated spread from price changes | Use when data is incomplete |
| **Amihud Illiquidity** | |return| / volume | Illiquidity ratio (higher = less liquid) |

### Market Impact Models

**Linear Impact:** Δp = λ × Q (Kyle's lambda)
- Q = signed order quantity
- λ = permanent impact per unit
- Permanent + temporary components

**Square-Root Impact:** Δp = α × √Q
- Appears empirically across equities
- Scales with volatility and participation rate

## Common Tasks

### 1. Reconstruct LOB from Trade/Quote Data
**What:** Build full order book state from raw FIX/WebSocket deltas
**Output:** Sequence of `{bid, ask, bid_sz[0:10], ask_sz[0:10]}` snapshots at tick times

```python
# Pseudocode pattern:
class OrderBook:
    def __init__(self):
        self.bids = {}  # price -> cumulative size
        self.asks = {}
    
    def update(self, side: str, price: float, qty: float):
        """Process order book update."""
        if qty == 0:  # Cancel
            del self.bids[price] if side == 'bid' else self.asks[price]
        else:  # Add/modify
            self.bids[price] = qty if side == 'bid' else self.asks[price] = qty
    
    def get_snapshot(self, depth=10):
        """Return top N levels."""
        return {
            'bid': sorted(self.bids.items())[-depth:],
            'ask': sorted(self.asks.items())[:depth],
        }
```

### 2. Decompose Bid-Ask Spread
**What:** Estimate how much of the spread is due to inventory risk vs. adverse selection

**Methods:**
- **Roll (1984):** Estimate from trade price autocorrelation
- **Effective spread:** Compare execution price to mid-price
- **Roll decomposition:** c_inv + c_adv where c_inv ≈ roll/2

### 3. Estimate Price Impact
**What:** Quantify how much an order moves the market

**Kyle's Lambda:** λ = price_change / (signed order flow)
- Regress: Δmid_t = α + λ × Q_t + ε_t
- λ increases with volatility, decreases with volume

### 4. Detect Market Microstructure Phenomena

- **Bid-ask bounce:** Prices alternate between bid/ask (reversal in next tick)
- **Tick direction (bid/ask rule):** Use trade price vs recent prices to infer if buyer or seller initiated
- **Tick clustering:** Prices tend to cluster on even $/cent levels (e.g., 100.00 vs 100.01)
- **Order flow toxicity:** Probability an order is informed vs. liquidity-seeking

## Data Structures

### Tick Record
```python
@dataclass
class Tick:
    ts_ns: int                # Nanosecond timestamp
    symbol: str              # e.g., 'AAPL'
    bid: float              # Best bid price
    ask: float              # Best ask price
    bid_size: float         # Size at best bid
    ask_size: float         # Size at best ask
    last: float             # Last trade price
    volume: float           # Last trade volume
    seq_num: int            # Message sequence number
```

### LOB Snapshot
```python
@dataclass
class LOBSnapshot:
    ts_ns: int
    symbol: str
    bids: List[Tuple[float, float]]   # [(price, size), ...]
    asks: List[Tuple[float, float]]
```

## Latency Considerations

- **Quote delay:** 10–100 μs (exchange to client)
- **Compute (microstructure metrics):** 1–10 μs
- **Data storage (Parquet write):** 100–1000 μs per record

**Rule of thumb:** If you're computing microstructure features real-time, < 50 μs total for 1 tick.

## Common Pitfalls

❌ **Using trade prices directly** → Bid-ask bounce causes spurious reversions  
✅ Use mid-price or VWAP

❌ **Not accounting for partial fills** → Kyle's lambda estimates biased  
✅ Accumulate order quantity over multiple messages

❌ **Ignoring stale quotes** → Your impact estimate is on outdated data  
✅ Check timestamp, verify updates within last 1 second

❌ **Comparing spreads across symbols** → Spreads scale with volatility  
✅ Normalize: spread / mid_price or basis points

## Key References

- **Gould et al. (2013):** Limit order books (comprehensive empirical review)
- **Harris (2003):** Trading and Exchanges (practitioner reference)
- **Kyle (1985):** Continuous auctions and insider trading
- **Roll (1984):** A simple implicit measure of the effective bid-ask spread
