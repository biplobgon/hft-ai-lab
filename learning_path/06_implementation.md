# 06 — Implementation: Build Real Features and Code Patterns

Practical coding patterns, feature engineering, and production-ready practices. This module takes **8–10 hours** (hands-on).

---

## Part 1: Code Organization

Follow repository conventions for modules:

```
hft_ai_lab/
├── 01_market_microstructure/
├── 02_feature_engineering/
├── 03_alpha_research/
├── 04_backtesting/
└── learning_path/
```

### Recommended File Layout for a New Feature

```
02_feature_engineering/
├── features/
│   ├── queue_imbalance.py
│   └── depth_ratio.py
├── tests/
│   └── test_features.py
└── README.md
```

---

## Part 2: Feature Engineering Patterns

### Statistical Features

- **Queue imbalance**: (bid_qty - ask_qty) / (bid_qty + ask_qty)
- **Depth ratio**: Size at top 5 bids / size at top 5 asks
- **VWAP**: Volume-weighted average price

```python
import numpy as np

# VWAP
def vwap(prices, volumes):
    return np.sum(prices * volumes) / np.sum(volumes)

# Queue imbalance
def queue_imbalance(bid_qty, ask_qty):
    return (bid_qty - ask_qty) / (bid_qty + ask_qty + 1e-9)

# Depth ratio
def depth_ratio(bid_depth, ask_depth):
    return (sum(bid_depth) / (sum(ask_depth) + 1e-9))
```

### Signal Normalization

Always normalize features to stable scales:

```python
# Z-score normalization
mean = np.mean(feature_series)
std = np.std(feature_series) + 1e-9
z = (feature_series - mean) / std

# 0-1 normalization
min_v, max_v = np.min(feature_series), np.max(feature_series)
norm = (feature_series - min_v) / (max_v - min_v + 1e-9)
```

---

## Part 3: Vectorization & Performance

### Use NumPy / Numba for speed

```python
import numpy as np
from numba import njit

@njit
def compute_returns(prices):
    n = len(prices)
    returns = np.empty(n-1)
    for i in range(n-1):
        returns[i] = prices[i+1] / prices[i] - 1
    return returns
```

### Avoid Python loops on ticks
Process arrays in batches when possible.

---

## Part 4: Testing Patterns

### Unit Test Example (pytest)

```python
# tests/test_features.py
import numpy as np
from 02_feature_engineering.features.queue_imbalance import queue_imbalance


def test_queue_imbalance():
    assert queue_imbalance(1000, 500) > 0
    assert queue_imbalance(500, 1000) < 0
```

### Integration Tests
- Simulate market data from recorded L2 snapshots
- Run strategy end-to-end in backtesting mode
- Assert that no NaNs and P&L within reasonable bounds

---

## Part 5: Logging & Observability

### Logging Guidelines
- Use structured logging (JSON) with keys: `ts_ns`, `symbol`, `event`, `value`
- Set log levels: DEBUG, INFO, WARN, ERROR

```python
import logging

logger = logging.getLogger('hft')
handler = logging.StreamHandler()
formatter = logging.Formatter('%(asctime)s %(levelname)s %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)
logger.setLevel(logging.INFO)

logger.info('feature_computed', extra={'feature': 'queue_imbalance', 'value': 0.32})
```

### Metrics
- Use Prometheus for counters/gauges: `orders_sent_total`, `fills_total`, `latency_p95`

---

## Part 6: Configuration & Reproducibility

### YAML config example

```yaml
strategy:
  name: queue_imbalance_v1
  threshold: 0.2
  max_position: 1000
  fee_bps: 0.1

backtest:
  start: 2020-01-01
  end: 2021-01-01
  initial_capital: 1000000
```

### Seed randomness
Set random seeds for reproducibility in experiments:

```python
import numpy as np
np.random.seed(42)
```

---

## Part 7: Code Review Checklist

Before merging code:
- [ ] Type hints present
- [ ] Docstrings for public functions
- [ ] Unit tests added for new logic
- [ ] Performance benchmarks included if heavy
- [ ] Configurations validated
- [ ] Linting: `black`, `flake8`, `pylint`

---

## Part 8: Hands-on Exercise

### Task: Implement `queue_imbalance` feature module

1. Create: `02_feature_engineering/features/queue_imbalance.py`
2. Implement `queue_imbalance(bid_qty, ask_qty)` with unit tests
3. Benchmark speed for 1M ticks using NumPy vs pure Python

```python
# Benchmark example
import numpy as np
from time import perf_counter

n = 1_000_000
bids = np.random.randint(1, 1000, n)
asks = np.random.randint(1, 1000, n)

start = perf_counter()
imbl = (bids - asks) / (bids + asks + 1e-9)
end = perf_counter()
print(f"Vectorized time: {end - start:.3f}s")
```

---

## Part 9: Next Steps

✅ Implement features and unit tests
✅ Measure performance and optimize bottlenecks
✅ Integrate features into backtesting pipeline

**Next:** [07_backtesting.md](07_backtesting.md)

---

## References

- **McKinney (Python for Data Analysis)**
- **Numba docs:** https://numba.pydata.org/
- **Prometheus client:** https://pypi.org/project/prometheus-client/

*Now implement features and ensure they're testable and fast.*
