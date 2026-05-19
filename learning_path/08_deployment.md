# 08 — Deployment & Monitoring: Going Live Safely

Deploy trading systems with safety, observability, and rollback plans. This module takes **3–4 hours**.

---

## Part 1: Deployment Options

### Local vs Cloud vs Co-located
- **Local:** Development and paper trading (low cost)
- **Cloud:** Scalable, but higher latency to exchanges
- **Co-located/VPS near exchange:** Lowest latency, used by HFT firms

**HFT preference:** Co-location or private network connections

---

## Part 2: Pre-Deployment Checklist

- [ ] Unit tests pass
- [ ] Integration tests pass against simulated exchange
- [ ] Risk limits configured
- [ ] Monitoring & logging enabled
- [ ] Auto-circuit breakers implemented
- [ ] Deployment runbook documented

---

## Part 3: Observability

### Logs
- Structured logs with `ts_ns`, `symbol`, `event`, `order_id`, `price`, `qty`
- Retain logs for at least 90 days for audits

### Metrics (Prometheus)
- `orders_sent_total`
- `fills_total`
- `latency_p50`, `latency_p95`, `latency_p99`
- `pnl_realized`, `pnl_unrealized`

### Traces
- Use distributed tracing for end-to-end latency (`opentracing`, `jaeger`)

---

## Part 4: Risk Controls in Production

### Circuit Breakers
- Stop trading if daily loss > X
- Stop trading if p99 latency > Y ms
- Stop trading if position > Z

```python
if daily_loss > max_daily_loss:
    enter_failsafe_mode()
    notify('Daily loss exceeded, trading halted')

if latency_p99 > latency_threshold:
    enter_failsafe_mode()
    notify('High latency, trading halted')
```

### Kill Switches
- Manual kill via runbook
- Automated kill based on monitoring alerts
- Ensure kill switch removes the system from market access

---

## Part 5: Versioning & Rollbacks

- Tag releases (semantic versioning)
- Blue/Green deploys for minimal downtime
- Rollback plan: revert to last known-good tag, unfirewall network if necessary

---

## Part 6: Paper Trading & Canary Releases

- Start with paper trading against real market data
- Canary small traffic into production for a few minutes
- Observe behavior, then scale up

---

## Part 7: Data Retention & Audits

- Store all raw market data (L1/L2) for at least 1 year
- Store all orders and fills for auditability
- Use immutable storage for compliance (S3 with versioning)

---

## Part 8: Monitoring Dashboards

Essential dashboard panels:
- Equity curve (real-time)
- Orders per second
- Fill rate
- Latency percentiles
- Daily P&L vs thresholds
- Open positions

---

## Part 9: Disaster Recovery

- Backup network routes
- Have secondary execution path (another broker)
- Automate failover to secondary when latency or fills drop

---

## Part 10: Post-Deployment Checklist

- Monitor first 24 hours closely
- Validate PnL vs expectations
- Check for survivors (orders not cancelled)
- Verify logs and metrics collection

---

## Practice Exercise: Paper Trade

1. Connect to exchange sandbox or replay historical data
2. Run strategy in paper mode for 24 hours
3. Log all orders, fills, and metrics
4. Compare simulated PnL vs expected backtest
5. Tune slippage model and risk limits

---

## Next Steps

✅ Configure monitoring
✅ Implement circuit breakers
✅ Start with paper trading
✅ Canary deploy to small production window

**Next:** [reference_glossary.md](reference_glossary.md)

---

## References

- **NIST guidelines** for system availability and monitoring
- **Exchange sandbox docs** for test connectivity

*You're now ready to deploy safely — but never without robust monitoring.*
