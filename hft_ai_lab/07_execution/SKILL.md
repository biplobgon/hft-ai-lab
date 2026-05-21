---
name: Order Execution & Routing
description: SKILL — TWAP/VWAP execution, latency optimization, order routing algorithms
module: 07_execution
---

# ⚡ SKILL — Order Execution & Routing

## Overview
Execution is where **strategy meets market reality**. This module handles:
- **Order lifecycle management** (submission → fill → settlement)
- **Execution algorithms** (TWAP, VWAP, minimize slippage)
- **Latency profiling** (identify bottlenecks)
- **Smart order routing** (venue selection, rebate optimization)

**Principle:** Speed matters, but **reliability matters more**. A 100 μs faster order that fails is worse than 1 ms slower that fills reliably.

---

## Order Lifecycle

### States
```python
from enum import Enum

class OrderState(Enum):
    NEW = 'NEW'
    ACKNOWLEDGED = 'ACK'
    PARTIALLY_FILLED = 'PARTIAL'
    FILLED = 'FILLED'
    CANCELLED = 'CANCELLED'
    REJECTED = 'REJECTED'
```

### Order Object
```python
@dataclass
class Order:
    order_id: str           # UUID
    symbol: str
    side: str               # 'BUY' or 'SELL'
    qty: float              # Total quantity
    order_type: str         # 'MARKET', 'LIMIT', 'VWAP', 'TWAP'
    state: OrderState       # Current state
    
    # Execution details
    filled_qty: float = 0.0
    avg_fill_price: float = 0.0
    limit_price: float = None
    
    # Timestamps
    ts_created_ns: int = None
    ts_acknowledged_ns: int = None
    ts_filled_ns: int = None
    ts_cancelled_ns: int = None
    
    # Execution algorithm params
    algo_params: Dict = None
    
    def __post_init__(self):
        if self.order_id is None:
            self.order_id = str(uuid.uuid4())
        if self.ts_created_ns is None:
            self.ts_created_ns = time.time_ns()
    
    def latency_to_ack_ns(self) -> int:
        """Latency to acknowledgment (ns)."""
        if self.ts_acknowledged_ns is None:
            return None
        return self.ts_acknowledged_ns - self.ts_created_ns
    
    def latency_to_fill_ns(self) -> int:
        """Latency to full fill (ns)."""
        if self.ts_filled_ns is None:
            return None
        return self.ts_filled_ns - self.ts_created_ns
```

### State Machine
```python
class OrderStateMachine:
    def __init__(self):
        self.valid_transitions = {
            OrderState.NEW: [OrderState.ACKNOWLEDGED, OrderState.REJECTED],
            OrderState.ACKNOWLEDGED: [
                OrderState.PARTIALLY_FILLED,
                OrderState.FILLED,
                OrderState.CANCELLED
            ],
            OrderState.PARTIALLY_FILLED: [
                OrderState.PARTIALLY_FILLED,
                OrderState.FILLED,
                OrderState.CANCELLED
            ],
            OrderState.FILLED: [],
            OrderState.CANCELLED: [],
            OrderState.REJECTED: [],
        }
    
    def transition(self, order: Order, new_state: OrderState) -> bool:
        """Validate and apply state transition."""
        if new_state not in self.valid_transitions.get(order.state, []):
            logging.warning(
                f"Invalid transition: {order.state} -> {new_state}"
            )
            return False
        
        order.state = new_state
        return True
```

---

## Execution Algorithms

### TWAP (Time-Weighted Average Price)
```python
class TWAPExecutor:
    def __init__(self, order: Order, duration_seconds: float = 60.0,
                 interval_seconds: float = 1.0):
        self.order = order
        self.duration = duration_seconds
        self.interval = interval_seconds
        
        # Calculate slice qty
        n_slices = int(duration_seconds / interval_seconds)
        self.qty_per_slice = order.qty / n_slices
        self.slices = [self.qty_per_slice] * n_slices
        
        self.start_time_ns = time.time_ns()
        self.slice_idx = 0
    
    def get_next_slice_qty(self) -> float:
        """Return qty to execute in current time slice."""
        elapsed_ns = time.time_ns() - self.start_time_ns
        elapsed_sec = elapsed_ns / 1e9
        
        expected_slice = int(elapsed_sec / self.interval)
        
        if expected_slice < len(self.slices):
            self.slice_idx = expected_slice
            return self.slices[self.slice_idx]
        else:
            # Final slice
            return self.order.qty - self.order.filled_qty
```

### VWAP (Volume-Weighted Average Price)
```python
class VWAPExecutor:
    def __init__(self, order: Order, volume_data: pd.DataFrame,
                 duration_seconds: float = 60.0):
        """
        Args:
            volume_data: DataFrame with columns [timestamp, volume, mid_price]
        """
        self.order = order
        self.volume_data = volume_data
        self.duration = duration_seconds
        
        # Estimate total volume during execution window
        self.total_volume = volume_data['volume'].sum()
        
        # Slice order proportional to expected volume
        self.volume_slices = volume_data['volume'] / self.total_volume * order.qty
    
    def get_participation_rate(self) -> float:
        """Expected market share of volume (limit to ~10%)."""
        return min(0.1, self.order.qty / self.total_volume)
    
    def calculate_vwap_target(self) -> float:
        """VWAP from volume data."""
        return (self.volume_data['mid_price'] * self.volume_data['volume']).sum() / self.total_volume
    
    def estimate_execution_price(self) -> float:
        """Estimate price we'll achieve at given participation rate."""
        vwap = self.calculate_vwap_target()
        par_rate = self.get_participation_rate()
        
        # Participation > 10% usually incurs market impact
        impact = 0.001 * par_rate ** 0.5  # Square-root impact model
        
        if self.order.side == 'BUY':
            return vwap * (1 + impact)
        else:
            return vwap * (1 - impact)
```

---

## Latency Profiling

```python
import time

class LatencyProfiler:
    def __init__(self):
        self.latencies = {
            'order_submission': [],      # Submit to ACK
            'market_data_update': [],    # Quote to visible
            'decision_to_submit': [],    # Signal to order submission
            'fill_latency': [],          # Submit to fill
        }
    
    def measure_order_submission(self, order: Order):
        """Measure end-to-end order latency."""
        lat_ns = order.latency_to_fill_ns()
        if lat_ns:
            self.latencies['fill_latency'].append(lat_ns)
    
    def get_statistics(self) -> Dict[str, Dict]:
        """Compute latency stats."""
        stats = {}
        for label, times_ns in self.latencies.items():
            if times_ns:
                times_us = [t / 1000 for t in times_ns]  # Convert to microseconds
                stats[label] = {
                    'p50_us': np.percentile(times_us, 50),
                    'p95_us': np.percentile(times_us, 95),
                    'p99_us': np.percentile(times_us, 99),
                    'max_us': max(times_us),
                    'mean_us': np.mean(times_us),
                }
        return stats
    
    def print_report(self):
        """Print latency report."""
        stats = self.get_statistics()
        print("=" * 60)
        print("LATENCY PROFILE REPORT")
        print("=" * 60)
        for label, s in stats.items():
            print(f"\n{label}:")
            print(f"  p50:   {s['p50_us']:>8.2f} μs")
            print(f"  p95:   {s['p95_us']:>8.2f} μs")
            print(f"  p99:   {s['p99_us']:>8.2f} μs")
            print(f"  max:   {s['max_us']:>8.2f} μs")
            print(f"  mean:  {s['mean_us']:>8.2f} μs")
```

---

## Order Router

```python
from enum import Enum

class Venue(Enum):
    NASDAQ = 'NASDAQ'
    NYSE = 'NYSE'
    CBOE = 'CBOE'

class VenueParams:
    def __init__(self, venue: Venue, maker_rebate: float = 0.0001,
                 taker_fee: float = 0.0002, connectivity_latency_us: float = 100):
        self.venue = venue
        self.maker_rebate = maker_rebate
        self.taker_fee = taker_fee
        self.connectivity_latency_us = connectivity_latency_us

class SmartOrderRouter:
    def __init__(self):
        self.venues = {
            Venue.NASDAQ: VenueParams(Venue.NASDAQ, maker_rebate=0.00015),
            Venue.NYSE: VenueParams(Venue.NYSE, maker_rebate=0.0001),
            Venue.CBOE: VenueParams(Venue.CBOE, taker_fee=0.00025),
        }
        self.venue_inventory = {v: 0 for v in Venue}
    
    def select_venue(self, order: Order, tick_data: Dict) -> Venue:
        """Smart venue selection based on order type & rebates."""
        if order.order_type == 'LIMIT':
            # Limit orders are passive → seek rebate
            best_venue = max(
                self.venues.keys(),
                key=lambda v: self.venues[v].maker_rebate
            )
        else:
            # Market orders are aggressive → minimize fees
            best_venue = min(
                self.venues.keys(),
                key=lambda v: self.venues[v].taker_fee
            )
        
        return best_venue
    
    def route_order(self, order: Order, tick_data: Dict) -> List[Order]:
        """Route single order (or split across venues)."""
        venue = self.select_venue(order, tick_data)
        
        # Update inventory
        self.venue_inventory[venue] += order.qty
        
        return [order]  # Could split if needed
    
    def get_routing_report(self) -> Dict:
        """Summary of volume routed to each venue."""
        return {v.value: qty for v, qty in self.venue_inventory.items()}
```

---

## Performance Benchmarks

```python
class ExecutionBenchmark:
    """Benchmark execution vs. theoretical VWAP."""
    
    @staticmethod
    def vs_vwap(executed_price: float, executed_qty: float,
                vwap: float, side: str) -> float:
        """Slippage vs. VWAP (bps)."""
        slippage_bps = (executed_price - vwap) / vwap * 10000
        if side == 'BUY':
            return slippage_bps  # Positive is worse (paid more)
        else:
            return -slippage_bps  # Negative is worse (received less)
    
    @staticmethod
    def participation_rate(order_qty: float, total_volume: float) -> float:
        """% of market volume participated."""
        return (order_qty / total_volume) * 100
    
    @staticmethod
    def market_impact_cost(participation_rate: float,
                          volatility: float) -> float:
        """Estimate market impact (bps)."""
        return participation_rate ** 0.5 * volatility * 10000
```

---

## Common Execution Pitfalls

❌ **Fire-and-forget orders** → No monitoring, unaware of failures  
✅ Implement acknowledgment + fill tracking

❌ **Assuming immediate fills** → Orders sit for 100+ ms unfilled  
✅ Use latency-aware fill probability estimates

❌ **Ignoring rebates** → Leave money on table at maker venues  
✅ Route passive orders to highest rebate venues

❌ **Not scaling participation rate** → Front-run yourself  
✅ Keep orders < 10% of volume

---

## References

- **Almgren & Chriss (2001):** Optimal execution of portfolio transactions
- **Cartea & Jaimungal (2016):** Algorithmic trading with state-dependent execution signals
- **FIX Protocol Specification:** https://www.fixtrading.org
