# 01 — Financial Fundamentals: How Markets Work

Learn the basics of financial markets, trading, and instruments. This module takes **2–3 hours**.

---

## Part 1: What is a Financial Market?

A market is a **system where buyers and sellers exchange assets** at prices they agree on.

### Key Players

| Player | Role | Example |
|--------|------|---------|
| **Retail investor** | Buys/sells for personal wealth | You buying 10 Apple shares |
| **Institutional investor** | Manages large pools (funds, pensions) | BlackRock managing $10B |
| **Market maker** | Buys and sells constantly; profits from spread | Jane Street trading desk |
| **High-freq trader** | Executes 1000s of trades per second; tiny profits each | This repository's target |
| **Regulator** | Ensures market integrity | SEC in the US |

### Markets
- **Equities (stocks):** Ownership in companies (Apple, Tesla, etc.)
- **Fixed income (bonds):** Loans to companies/governments
- **Derivatives:** Contracts on underlying assets (options, futures)
- **Crypto:** Decentralized digital assets
- **Forex (FX):** Currency pairs (USD/EUR)

**HFT focus:** Mostly equities and crypto; some derivatives

---

## Part 2: How Stock Prices Happen

### The Order Book

A stock exchange maintains an **electronic order book** (list of buy/sell orders):

```
                    APPLE (AAPL) Order Book
                    
Ask Side (Sellers):                Bid Side (Buyers):
Price  | Qty        Price | Qty
150.05 | 1000       150.00 | 500  ← Best bid
150.06 | 2000       149.99 | 1500
150.07 | 1500       149.98 | 800
150.08 | 3000       149.97 | 2000

Mid-price (mid) = (150.05 + 150.00) / 2 = 150.025
Spread = 150.05 - 150.00 = 0.05 (5 cents)
```

### Supply & Demand
- **High demand** (more buyers) → Price goes up
- **High supply** (more sellers) → Price goes down
- **Market makers** provide liquidity by always quoting both sides

### Trade Execution
```
1. Alice submits: BUY 100 shares at $150.00 (market order)
   → Order book looks for sellers
   → Matches with Bob's ASK 100 @ $150.05
   → Trade executes: Alice pays $15,005 total

2. Order book becomes:
   ASK: 150.06 | 2000  (next best)
   BID: 150.00 | 500   (if Alice wanted only 100)
```

### Key Insight
**The spread (bid-ask difference) is the cost of immediate trading.** Alice wanted $150, but paid $150.05 because she needed execution *now*.

---

## Part 3: Key Metrics

### Price & Returns

```python
# Price over time
day0_price = 150.00
day1_price = 151.50
daily_return = (day1_price - day0_price) / day0_price
# daily_return = 0.01 = 1% (or 100 basis points)

# Multi-day returns (geometric)
returns = [0.01, -0.005, 0.02, -0.01, 0.015]  # 5 days
cumulative_return = np.prod(1 + np.array(returns)) - 1  # 2.88%

# Annualized return (assuming 252 trading days/year)
daily_return = 0.001  # 0.1% per day
annualized = (1 + daily_return) ** 252 - 1  # 28.5% per year
```

### Volatility

Volatility = standard deviation of returns. Measures **risk / uncertainty**.

```python
import numpy as np

returns = np.array([0.01, -0.005, 0.02, -0.01, 0.015])
daily_vol = np.std(returns)  # ≈ 0.0127 = 1.27%
annualized_vol = daily_vol * np.sqrt(252)  # ≈ 20% per year
```

**Interpretation:** With 20% vol, prices swing ~20% per year on average.

### Sharpe Ratio

Reward-to-risk metric: How much return per unit of risk?

```python
annual_return = 0.10  # 10% expected return
annual_vol = 0.15     # 15% volatility
risk_free_rate = 0.02  # 2% (savings account)

sharpe = (annual_return - risk_free_rate) / annual_vol
# sharpe = (0.10 - 0.02) / 0.15 = 0.53

# Rule of thumb:
# Sharpe < 1.0:  Decent
# Sharpe 1.0–2.0: Good
# Sharpe > 2.0:   Excellent (and rare)
```

---

## Part 4: Market Mechanics

### Market Hours
- **US equities:** 9:30 AM – 4:00 PM Eastern (6.5 hours)
- **Pre-market:** 4:00 AM – 9:30 AM (lower volume, higher spreads)
- **After-hours:** 4:00 PM – 8:00 PM (low volume, very wide spreads)
- **HFT focus:** Peak hours (10 AM – 3 PM) where volume is highest

### Order Types

| Type | Behavior | Use |
|------|----------|-----|
| **Market** | Immediate execution at best available price | You need fill now |
| **Limit** | Buy at price or lower; sell at price or higher | You're patient, want good price |
| **Stop-loss** | Sells if price drops below threshold | Risk management |
| **Trailing stop** | Sells if price drops X% from high | Dynamic protection |
| **Iceberg** | Shows small qty, hides rest | Big orders, avoid moving market |

### Trade Costs

```python
# Scenario: Buy 100 shares of AAPL @ $150

# Cost 1: Half-spread (you hit ask, not mid)
bid = 150.00
ask = 150.05
cost_spread = ask - 150.00  # You paid 5 cents extra = 0.05

# Cost 2: Market impact (your large order moves price)
impact = 0.02  # Price moved against you by 2 cents
cost_impact = impact

# Cost 3: Commission (exchange + broker fees)
commission_bps = 0.1  # 0.1 basis points = 0.001%
cost_commission = 150 * 0.001 * 0.01  # = 0.015

# Total cost
total_cost = cost_spread + cost_impact + cost_commission
# ≈ 0.07 per share × 100 = $7 total = 0.0467% of $15,000

print(f"Execution cost: {total_cost / (150 * 100) * 10000:.2f} bps")
```

**Key lesson:** Even "tiny" spreads add up. 0.05% × 10 trades/day × 250 days = 12.5% annual drag.

---

## Part 5: Market Players & Strategies

### Market Makers
Buy low, sell high constantly. Profit from **spread**:
```
Buy @ $150.00
Sell @ $150.05
Profit = $0.05 per share (spread)
Risk = Price moves; holding inventory
```

### Trend Followers / Momentum Traders
Follow price direction:
```
Price up → BUY (expect continued up)
Price down → SELL (expect continued down)
Profit = Price continuation
Risk = Reversal (mean reversion)
```

### Mean Reversion Traders
Bet on price reversal:
```
Price unusually high → SELL (expect drop back to average)
Price unusually low → BUY (expect bounce back)
Profit = Reversion to mean
Risk = Trend continues (opposite direction)
```

### Arbitrageurs
Exploit price differences:
```
Stock X: $100 in market A, $99 in market B
Buy in B, sell in A: Profit $1 (risk-free)
```

**HFT typically combines:** Market making + arbitrage + high-speed mean reversion

---

## Part 6: Risk & Regulation

### Market Risk
Stock can go down, wiping out investment. Mitigation:
- Diversification (many stocks)
- Stop-losses (automatic selling at loss threshold)
- Options (insurance contracts)

### Liquidity Risk
Can't sell when you want to. Mitigation:
- Trade liquid stocks (high volume, tight spreads)
- Avoid market hours when volume drops
- Size orders carefully (don't move market too much)

### Counterparty Risk
Broker/exchange goes bust, you lose money. Mitigation:
- Use regulated exchanges
- FDIC insurance (for brokers)
- Segregated accounts

### Regulations
- **SEC (US):** Market integrity, insider trading rules
- **FINRA:** Broker regulation
- **Dodd-Frank:** Post-2008 reforms, position limits
- **Market manipulation rules:** Can't trade to artificially move price
- **Circuit breakers:** Trading halts if price moves too fast

**For HFT:** Must follow SEC rules on:
- No wash trades (fake buying/selling to move price)
- No spoofing (placing/canceling orders to fake demand)
- Appropriate position limits (can't be too concentrated)

---

## Part 7: A Day in the Life

### 8:00 AM
Market makers fire up systems. Risk managers set daily loss limits.

### 9:30 AM (Market Open)
Highest volatility. Volumes spike as overnight news gets priced in.

### 10:00 AM – 3:00 PM (Normal Trading)
Steady flow. Most HFT happens here. Spreads tight (~0.01–0.05).

### 3:55 PM (Market Close Approaching)
Positions get squared. Volatility can spike. Spreads widen.

### 4:00 PM (Close)
Positions closed. Overnight risk turned off.

---

## Part 8: Key Takeaways

### ✅ DO Understand
1. **Order book is ground truth:** All prices stem from buy/sell imbalance
2. **Spreads are real costs:** 0.05% seems small but compounds
3. **Liquidity varies:** Tight spreads 10 AM–3 PM, wide spreads at open/close
4. **Competition is fierce:** Market makers, algo traders, and quants all fight for edges
5. **Volatility creates opportunity:** Higher vol = more price movement = more trades possible

### ❌ DON'T Assume
1. ~~You can buy at mid-price~~ (You hit bid/ask, pay spread)
2. ~~Backtests show what you'll actually earn~~ (Add fees/slippage, subtract 30–50%)
3. ~~Big traders can hide~~ (Your orders move price)
4. ~~Past performance predicts future~~ (Especially in fast-changing markets)
5. ~~Speed alone makes money~~ (You need edge + reliability)

---

## Practice Exercise

### Exercise 1: Calculate Costs
```python
# Scenario:
# You want to buy 500 shares of AAPL
# Bid: $150.00, Ask: $150.02
# Your broker charges 0.5 bps

bid, ask = 150.00, 150.02
qty = 500
broker_fee_bps = 0.5

# Q1: What's the spread in bps (basis points)?
spread_bps = (ask - bid) / ((bid + ask) / 2) * 10000
print(f"Spread: {spread_bps:.2f} bps")

# Q2: Cost of spread
spread_cost = (ask - bid) * qty

# Q3: Broker fee
broker_cost = ask * qty * (broker_fee_bps / 10000)

# Q4: Total cost vs order value
order_value = ask * qty
total_cost = spread_cost + broker_cost
cost_pct = total_cost / order_value * 100

print(f"Total cost: ${total_cost:.2f} ({cost_pct:.4f}%)")
```

### Exercise 2: Understand Volatility
```python
# AAPL prices: last 5 days
prices = np.array([150.00, 150.50, 149.00, 151.00, 150.50])
returns = np.diff(prices) / prices[:-1]
daily_vol = np.std(returns)
annual_vol = daily_vol * np.sqrt(252)

print(f"Daily volatility: {daily_vol:.3%}")
print(f"Annualized volatility: {annual_vol:.3%}")

# Q: If expected return is 10%, what's the Sharpe ratio?
expected_return = 0.10
risk_free = 0.02
sharpe = (expected_return - risk_free) / annual_vol
print(f"Sharpe ratio: {sharpe:.2f}")
```

---

## Next Steps

✅ Understand order books, bid-ask spreads, costs
✅ Know key metrics: returns, volatility, Sharpe
✅ Familiar with market structure and regulations
✅ Ready to learn market microstructure in detail

**Next:** [02_market_microstructure_basics.md](02_market_microstructure_basics.md)

---

## References

- **Harris (2003):** Chapter 2 (Market Organization)
- **Investopedia:** Stock Market, Trading, Order Types (free articles)
- **CME Glossary:** https://www.cmegroup.com/education/glossary (definitions)

*Time to get into the gory details of how prices really move...*
