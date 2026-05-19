# 07 — Backtesting: Validation & Pitfalls

Design rigorous backtests and avoid common traps. This module takes **8–10 hours** (hands-on).

---

## Part 1: Backtesting Basics

### Goals
- Test strategy logic end-to-end
- Measure realistic performance after costs
- Detect overfitting and look-ahead bias

### Core Loop

```python
for trade_event in historical_market_data:
    features = compute_features(trade_event)
    signal = strategy.generate_signal(features)
    if signal:
        # Simulate limit/mkt order with slippage and costs
        fill = simulate_execution(signal, trade_event)
        portfolio.update(fill)

# After loop: compute metrics
metrics = backtest_metrics(portfolio.returns)
```

---

## Part 2: Avoiding Look-Ahead Bias

### What is Look-Ahead Bias?
Using future data to make a trading decision at time t.

```python
# WRONG: using future price to compute today's feature
feature = (price_t_plus_1 - price_t) / price_t  # uses t+1 → look-ahead

# RIGHT: use only data up to time t
feature = (price_t - price_t_minus_1) / price_t_minus_1
```

### Common Sources
- Rolling windows computed with future values
- Using daily close price as fill price
- Leak from cross-validation splits

---

## Part 3: Transaction Cost Modeling

### Components
1. Half-spread (immediate cost)
2. Market impact (permanent)
3. Commission (per share or bps)

```python
def execution_cost(price, qty, mid_price, bid, ask):
    """Simulate execution cost for a market order."""
    # Assume you hit the ask for buys, bid for sells
    trade_price = ask if qty > 0 else bid
    half_spread = abs(trade_price - mid_price)
    commission = price * abs(qty) * 0.0001  # 1 bps
    impact = 0.0002 * (abs(qty) ** 0.5)  # simplistic sqrt impact
    total_cost = half_spread + commission + impact
    return total_cost
```

### Calibration
- Use historic fills to calibrate impact model
- Use alpha accounting to estimate realistic costs

---

## Part 4: Slippage

### What is Slippage?
Difference between simulated fill price and real-world executed price.

```python
# Conservative slippage model
slippage_pct = 0.0005  # 5 bps per trade
simulated_fill = trade_price * (1 + slippage_pct * np.sign(qty))
```

### Rule of thumb
- Add 30–50% extra slippage to optimistic backtests
- For HFT, slippage is lower but still significant when scaled

---

## Part 5: Walk-Forward Validation

### Why Walk-Forward?
Avoids overfitting by retraining periodically and testing on forward windows.

```python
# Example: 252-day train, 21-day test (walk-forward)
train_size = 252
test_size = 21

for start in range(0, len(data) - (train_size + test_size), test_size):
    train = data[start:start+train_size]
    test = data[start+train_size:start+train_size+test_size]
    model = train_model(train)
    results = backtest_on_test(model, test)
    collect_results(results)
```

### How to Report
- Aggregate metrics across walk-forward folds
- Report median and percentiles, not mean only

---

## Part 6: Purged K-Fold Cross-Validation

### The Problem
Overlapping samples cause leakage because training and test sets share nearby information.

### Purged CV
- Remove samples around test fold (purge windows)
- Helps to avoid leakage in time-series cross-validation

```python
# Pseudo-code
for fold in folds:
    test_idx = fold
    purge_idx = expand(test_idx, purge_window)
    train_idx = all_idx - test_idx - purge_idx
    model = train(data[train_idx])
    evaluate(model, data[test_idx])
```

---

## Part 7: Performance Metrics & Tearsheets

### Essential Metrics
- Cumulative return
- Annualized return
- Annualized volatility
- Sharpe ratio
- Max drawdown
- Win rate
- Turnover
- P&L per trade

### Example: Mini Tearsheets

```python
def tearsheet(returns):
    metrics = backtest_metrics(returns)
    print(metrics)
    # Plot equity curve, drawdowns, monthly returns
```

---

## Part 8: Monte Carlo & Robustness

### Randomize order of trades or perturb costs

```python
# Monte Carlo: resample returns with replacement
n_sim = 1000
sim_results = []
for i in range(n_sim):
    resampled = np.random.choice(returns, len(returns), replace=True)
    sim_results.append(backtest_metrics(resampled))

# Report distribution of Sharpe ratios
```

### Stress Tests
- Increase slippage by 2x, 5x
- Reduce liquidity (can't access top-of-book)
- Simulate fat-tail events

---

## Part 9: Implementation Checklist

- [ ] Use actual mid-price and realistic fills
- [ ] Include half-spread + impact + commission costs
- [ ] Use walk-forward validation for parameter tuning
- [ ] Purge samples around test folds
- [ ] Report median metrics across folds
- [ ] Run Monte Carlo for robustness

---

## Practice Exercise: Backtest with Realistic Costs

```python
# Pseudo-code
for t in historical_ticks:
    signal = strategy.compute(t)
    if signal:
        trade_price = simulate_fill(t, qty)
        cost = execution_cost(trade_price, qty, t.mid, t.bid, t.ask)
        portfolio.apply_trade(trade_price, qty, cost)

# After: produce tearsheet
tearsheet(portfolio.returns)
```

---

## Next Steps

✅ Implement realistic cost models
✅ Use walk-forward validation for tuning
✅ Purge data around folds to avoid leakage
✅ Run stress tests and Monte Carlo

**Next:** [08_deployment.md](08_deployment.md)

---

## References

- **Lopez de Prado (2018):** Chapters on backtesting best practices
- **Bailey et al.:** Research on overfitting in finance
- **Research papers:** Purged K-fold cross-validation for financial time series

*Next, ensure your system can move from backtest into production safely...*