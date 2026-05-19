# 02 — Market Microstructure 101: The Mechanics of Price Formation

Deep dive into how prices actually form, microsecond by microsecond. This module takes **3–4 hours**.

---

## Part 1: The Order Book is Everything

### What Is An Order Book?

The **order book is the source of truth** for prices. Every trade, every price move, every profit/loss comes from order book dynamics.

```
LEVEL 2 ORDER BOOK (AAPL) - 14:32:15.123456789

BIDS (Buyers)                  ASKS (Sellers)
Price    Qty     Size          Price    Qty     Size
$150.00  -500    500           $150.02  +1000   1000
$149.99  -1500   2000          $150.03  +800    1800
$149.98  -800    2800          $150.04  +2000   3800
$149.97  -2000   4800          $150.05  +1500   5300

Spread = $150.02 - $150.00 = $0.02 (2 cents)
Mid = ($150.02 + $150.00) / 2 = $150.01
Microprice = (150.00×1000 + 150.02×500)/(1000+500) = $150.007 (weighted by size)
```

### Why It Matters
- **Bid-ask spread** = your immediate trading cost
- **Queue depth** = liquidity available
- **Order flow** = who's aggressive (buying/selling) vs patient (posting limits)

---

## Part 2: Queue Imbalance (The Most Important HFT Signal)

### Definition
**Queue imbalance** measures: Are there more buyers or sellers resting on the book?

```python
def queue_imbalance(bid_qty, ask_qty):
    """Bid qty vs ask qty at best level."""
    return (bid_qty - ask_qty) / (bid_qty + ask_qty + 1e-9)

# Examples:
queue_imb = queue_imbalance(1000, 500)  # = 0.333
# Interpretation: 33% more buyers than sellers
# Prediction: Price likely to move UP

queue_imb = queue_imbalance(500, 1000)  # = -0.333
# Interpretation: 33% more sellers than buyers  
# Prediction: Price likely to move DOWN

queue_imb = queue_imbalance(750, 750)   # = 0.0
# Interpretation: Balanced
# Prediction: No directional bias
```

### Why It Predicts Price Movement

**Logic:**
1. If more buy orders (positive imbalance), aggressive sellers will match them
2. When buy orders get consumed, ask prices must go up to clear the market
3. Price rises to bring more sellers or scare away buyers

**Empirically:** Queue imbalance has ~55–60% predictive power for next-tick direction

### Code Example

```python
import numpy as np

# Simulate imbalance over time
timestamps = np.arange(0, 100)  # 100 ticks
imbalances = np.random.uniform(-1, 1, 100)
mid_prices = 150 + np.cumsum(imbalances * 0.01)  # Correlated with imbalance

# Measure correlation
correlation = np.corrcoef(imbalances[:-1], np.diff(mid_prices))[0, 1]
print(f"Correlation (imbalance → price change): {correlation:.3f}")
# Typical: 0.15–0.25 (statistically significant but not huge)
```

---

## Part 3: Bid-Ask Spread Decomposition

The spread has multiple components:

```
Total Spread = Inventory Cost + Adverse Selection Cost + Order Processing Cost

Example: Stock spread $150.00 bid, $150.05 ask
Total spread = $0.05

Inventory cost ($0.02):
  Market maker is long inventory from yesterday
  Raises ask to discourage more buyers, attract sellers

Adverse selection cost ($0.02):
  Informed traders might know stock is undervalued
  Market maker protects by widening spread

Order processing cost ($0.01):
  Exchange fees, latency costs, execution costs
```

### How Spreads Change

Spreads widen (get worse) when:
- 📈 Volatility increases (more uncertainty)
- 📉 Volume drops (less liquidity)
- 🕐 Market open/close (information asymmetry)
- 🚨 News events (sudden uncertainty)

Spreads tighten (get better) when:
- ✅ Normal hours (9:30 AM–3:55 PM)
- ✅ High volume (many traders)
- ✅ Calm conditions (low volatility)
- ✅ Large hedge funds provide liquidity

### Measurement

```python
# Historical spread data
bids = np.array([150.00, 150.01, 150.00, 150.02])
asks = np.array([150.05, 150.04, 150.03, 150.06])

spreads = asks - bids
spread_bps = spreads / ((bids + asks) / 2) * 10000  # In basis points

print(f"Avg spread: {np.mean(spreads):.4f}")
print(f"Avg spread (bps): {np.mean(spread_bps):.2f} bps")
print(f"Spread volatility: {np.std(spread_bps):.2f} bps")
```

---

## Part 4: Tick Direction Classification

### The Tick Rule

**Determine if a trade was initiated by buyer or seller** using price vs. recent history:

```python
def classify_tick(current_price, previous_price, last_trade_price):
    """Classify trade as initiated by buyer or seller.
    
    Returns:
        +1: Buyer initiated (price moved up or equal + last was up)
        -1: Seller initiated (price moved down or equal + last was down)
        0: Unknown
    """
    if current_price > previous_price:
        return 1  # Buyer initiated (price up)
    elif current_price < previous_price:
        return -1  # Seller initiated (price down)
    else:  # Price unchanged
        # Use last non-zero move
        if last_trade_price > previous_price:
            return 1
        elif last_trade_price < previous_price:
            return -1
        else:
            return 0

# Example:
prev_price = 150.00
curr_price = 150.05
last = 150.02

tick_direction = classify_tick(curr_price, prev_price, last)
print(f"Tick direction: {'+Buy initiated' if tick_direction > 0 else '-Sell initiated'}")
```

### Why It Matters

**Order flow classification** tells you who's being aggressive:
- Net buyer aggression → Price likely to rise
- Net seller aggression → Price likely to fall

This is especially powerful at market microstructure timescales (milliseconds).

---

## Part 5: Market Impact

### Definition

**Market impact** = permanent price change caused by your order.

### Linear Model (Kyle's Lambda)

```python
def kyles_lambda(price_change, order_imbalance):
    """Estimate Kyle's lambda (price impact per unit volume).
    
    λ = ΔP / Q
    
    λ: Price impact per share
    ΔP: Permanent price change
    Q: Order quantity (signed)
    """
    return price_change / order_imbalance if order_imbalance != 0 else 0

# Example:
# You buy 1000 shares, mid-price goes from $150.00 to $150.02
price_change = 0.02
qty_signed = 1000
lambda_val = kyles_lambda(price_change, qty_signed)
print(f"Kyle's lambda: {lambda_val:.6f} per share")

# Impact on 10k share order
impact_10k = lambda_val * 10000  # $0.20 per share
print(f"Impact of 10k order: ${impact_10k:.2f} per share")
```

### Square-Root Market Impact

Empirically, market impact follows square-root law:

```python
import numpy as np

def sqrt_market_impact(order_qty, daily_volume, volatility):
    """
    ΔP = α × sqrt(Q / V) × σ
    
    α ≈ 0.15–0.30 (empirical constant)
    Q: Order quantity
    V: Daily volume
    σ: Volatility
    """
    alpha = 0.20
    participation_rate = order_qty / daily_volume
    impact = alpha * np.sqrt(participation_rate) * volatility
    return impact

# Example:
order_qty = 50000
daily_volume = 10e6  # 10M shares/day
volatility = 0.15    # 15% annual vol = ~0.6% daily
mid_price = 150

impact_dollars = sqrt_market_impact(order_qty, daily_volume, volatility) * mid_price
print(f"Market impact: ${impact_dollars:.4f} per share")
# ≈ $0.013 per share

cost_bps = impact_dollars / mid_price * 10000
print(f"Market impact cost: {cost_bps:.2f} bps")
```

### Key Insight
Larger orders face exponentially worse impact. A 1% of daily volume order → sqrt(0.01) ≈ 10% impact at baseline.

---

## Part 6: Adverse Selection & Information

### The Bid-Ask Dilemma for Market Makers

```
Scenario: You're a market maker quoting AAPL

I quote:  BID $150.00 (willing to buy), ASK $150.05 (willing to sell)

Case 1: UNINFORMED trader (random buyer)
  → Buys from me @ $150.05
  → I bought same shares @ $150.00
  → Profit = $0.05 ✓ Good!

Case 2: INFORMED trader (knows stock will rise to $151)
  → Buys from me @ $150.05
  → Stock rises to $151
  → I'm stuck at $150, lose money ✗ Bad!

Problem: I don't know if buyer is informed or random!
Solution: Widen spread to protect against informed traders
  → New quote: BID $149.95, ASK $150.10
  → Spread = $0.15 (triple the original)
```

This is **adverse selection:** Market makers widen spreads as probability of information asymmetry increases.

### Information Events

Spreads explode on news:

```python
# Normal trading: Spread = 1 bp (1/100 of 1%)
spread_normal = 0.01 / 150 * 10000  # ≈ 0.67 bps

# After earnings announcement
spread_post_earnings = 1.0 / 150 * 10000  # ≈ 66 bps

print(f"Normal spread: {spread_normal:.2f} bps")
print(f"Post-earnings: {spread_post_earnings:.2f} bps")
# Spread increases 100x!
```

---

## Part 7: Volatility Patterns (The U-Shape)

### Intraday Volatility

Volatility isn't constant. It follows a characteristic U-shape:

```
Volatility (%)
    ^
    |       /\
    |      /  \
    |     /    \
    |    /      \________
    |   /                 \
    |  /                   \
    |_/____________________\___> Time
    9:30  12:00  15:55
    Open  Lunch  Close
```

### Explanation
- **Open (9:30):** Overnight news causes volatility spikes
- **Midday:** Steady state, info gets priced in
- **Close (3:55):** Position squaring, some volatility
- **Post-hours:** Very high vol, low liquidity (avoid!)

### Implication for HFT
- Best trading: 10:00–15:30 (steady conditions)
- Avoid: 9:30–9:45 (opening chaos), 15:50–16:05 (closing chaos)

---

## Part 8: Queue Behavior & Latency

### Getting to Front of Queue

When you post a limit order, you join a queue:

```
AAPL Ask Queue (who's selling first?)

Position | Trader       | Qty   | Time Posted
1        | Jane Street  | 2000  | 14:32:15.001234567
2        | Citadel      | 1500  | 14:32:15.002345678
3        | YOU          | 1000  | 14:32:15.003456789  ← You're 3rd
4        | Virtu        | 500   | 14:32:15.004567890

If Jane Street cancels (position 1), Citadel becomes 1st, you become 2nd.
When buyer comes in, they match Citadel first (they got there first).
```

### Latency Matters

```python
# If you post first, you get matched first

# Scenario 1: You post with 1ms latency
post_time = time.time_ns()
queue_position = 1  # First!
matched_probability = 0.9  # Likely to fill

# Scenario 2: Competitor posts with 50μs latency (20x faster)
competitor_latency = 50_000  # ns
your_latency = 1_000_000    # ns
queue_position = 2  # You're second

# They get filled first → You get worse price
```

This is why HFT firms pay millions for low-latency infrastructure!

---

## Part 9: Key Takeaways

### ✅ Core Concepts
1. **Order book** = source of all price data
2. **Queue imbalance** = powerful predictor of next-tick direction
3. **Spreads widen** = uncertainty increases
4. **Market impact** = order flow moves price
5. **Adverse selection** = MM widen on info risk
6. **Latency** = deterministic ordering of queue

### ❌ Common Mistakes
1. ~~Ignoring the bid-ask spread~~ (It's real cost, not noise)
2. ~~Assuming your orders don't move markets~~ (Large orders absolutely do)
3. ~~Posting orders at mid-price~~ (You get hit by better-informed traders)
4. ~~Thinking all strategies work at all times~~ (Microstructure effects vary wildly)
5. ~~Ignoring latency~~ (Microseconds determine who gets filled first)

---

## Practice Exercise: Simulate Order Book

```python
import numpy as np
from collections import defaultdict

class SimpleOrderBook:
    def __init__(self):
        self.bids = defaultdict(float)  # price -> qty
        self.asks = defaultdict(float)
    
    def add_bid(self, price, qty):
        self.bids[price] += qty
    
    def add_ask(self, price, qty):
        self.asks[price] += qty
    
    def cancel_bid(self, price, qty):
        self.bids[price] = max(0, self.bids[price] - qty)
        if self.bids[price] == 0:
            del self.bids[price]
    
    def get_imbalance(self):
        best_bid_qty = max(self.bids.values()) if self.bids else 0
        best_ask_qty = max(self.asks.values()) if self.asks else 0
        return (best_bid_qty - best_ask_qty) / (best_bid_qty + best_ask_qty + 1e-9)
    
    def get_spread(self):
        if not self.bids or not self.asks:
            return float('inf')
        best_bid = max(self.bids.keys())
        best_ask = min(self.asks.keys())
        return best_ask - best_bid

# Test it
book = SimpleOrderBook()
book.add_bid(150.00, 1000)
book.add_ask(150.02, 800)
print(f"Imbalance: {book.get_imbalance():.3f}")
print(f"Spread: ${book.get_spread():.2f}")
```

---

## Next Steps

✅ Understand order book as ground truth
✅ Know queue imbalance predicts direction
✅ Understand spread decomposition & impact
✅ Know latency determines queue position

**Next:** [03_statistical_concepts.md](03_statistical_concepts.md)

---

## References

- **Gould et al. (2013):** Limit Order Books (comprehensive review)
- **Cartea et al. (2015):** Ch. 2 (Market Impact)
- **Harris (2003):** Ch. 3 (Spreads and Prices)
- **Kyle (1985):** Continuous Auctions and Insider Trading

*Now that you understand price formation, let's measure it with statistics...*
