# 05 — Algorithm Design: Building Systems

Design robust, low-latency trading systems. This module takes **4–5 hours**.

---

## Part 1: System Architecture

A production HFT system has these layers:

```
┌─────────────────────────────────────────────────┐
│ Risk Management Layer (P&L limits, stops)       │
├─────────────────────────────────────────────────┤
│ Order Management (execution, fills, tracking)   │
├─────────────────────────────────────────────────┤
│ Signal Generation (queue imbalance, momentum)   │
├─────────────────────────────────────────────────┤
│ Feature Computation (normalize, aggregate)      │
├─────────────────────────────────────────────────┤
│ Market Data Layer (order book, ticks)           │
├─────────────────────────────────────────────────┤
│ Network Layer (exchange connection, latency)    │
└─────────────────────────────────────────────────┘
```

### Latency Budget

You have ~1000 microseconds (1 ms) per trade cycle:

```
Network in:     50 μs   (data arrives)
Feature comp:   200 μs  (normalize data)
Signal gen:     100 μs  (compute signal)
Order routing:  500 μs  (serialize, send to exchange)
Network out:    150 μs  (order in exchange queue)
────────────────────────
Total:          ~1000 μs (1 ms)
```

### Key Design Principles

1. **Single responsibility:** Each module has one job
2. **Latency awareness:** Every μs matters
3. **Fault tolerance:** Must handle network glitches
4. **Risk controls:** Circuit breakers, position limits
5. **Testability:** Backtestable + real-tradeable with same code

---

## Part 2: Event-Driven Architecture

### Event Loop

```python
class TradingEngine:
    def __init__(self):
        self.running = True
        self.queue = []
        self.portfolio = Portfolio()
        self.risk_monitor = RiskMonitor()
    
    def run(self):
        """Main event loop."""
        while self.running:
            # Step 1: Receive market data
            market_event = self.receive_market_data()  # Non-blocking
            
            if market_event:
                # Step 2: Compute features
                features = self.compute_features(market_event)
                
                # Step 3: Generate signal
                signal = self.generate_signal(features)
                
                # Step 4: Size position
                if signal != 0:
                    order_qty = self.calculate_position_size(signal)
                    
                    # Step 5: Check risk limits
                    if self.risk_monitor.check_limits(order_qty):
                        # Step 6: Send order
                        self.send_order(signal, order_qty)
                    
                    # Step 7: Monitor fills
                    fill_event = self.process_fills()
                    if fill_event:
                        self.portfolio.update(fill_event)
            
            # Sleep briefly to avoid busy-waiting
            time.sleep(0.001)  # 1ms (can be non-blocking with async)
```

### Event Types

```python
from dataclasses import dataclass

@dataclass
class MarketEvent:
    """Tick data arrives."""
    timestamp_ns: int
    symbol: str
    bid: float
    ask: float
    bid_size: int
    ask_size: int

@dataclass
class SignalEvent:
    """Strategy generates signal."""
    timestamp_ns: int
    symbol: str
    direction: int  # -1, 0, 1
    confidence: float  # 0.5-1.0

@dataclass
class OrderEvent:
    """Order sent to exchange."""
    order_id: str
    timestamp_ns: int
    symbol: str
    qty: int
    price: float  # Limit price, or 0 for market

@dataclass
class FillEvent:
    """Trade filled."""
    timestamp_ns: int
    order_id: str
    qty: int
    price: float
    commission: float
```

---

## Part 3: Data Flow & Latency

### Synchronous vs. Asynchronous

```python
# Synchronous (blocks, simple to understand, slow)
def sync_loop():
    while True:
        data = socket.recv(1024)  # Blocks until data arrives
        signal = compute_signal(data)
        if signal:
            socket.send(order)

# Asynchronous (non-blocking, fast, complex)
async def async_loop():
    while True:
        # Poll multiple sources concurrently
        market_task = asyncio.create_task(receive_market_data())
        fill_task = asyncio.create_task(receive_fills())
        
        # Wait for first event
        done, pending = await asyncio.wait(
            [market_task, fill_task],
            return_when=asyncio.FIRST_COMPLETED
        )
        
        for task in done:
            event = task.result()
            signal = compute_signal(event)
            if signal:
                await send_order(signal)
```

**HFT uses:** Asynchronous (non-blocking) architecture

---

## Part 4: Backpressure Handling

### The Problem

Market produces ticks faster than you can process:

```
Exchange sends:  100,000 ticks/second
Your system:     10,000 ticks/second processed

Result: 90% of ticks queued, growing buffer, latency increases
```

### Solution: Drop Old Data

```python
from collections import deque

class DataBuffer:
    def __init__(self, max_size=1000):
        self.buffer = deque(maxlen=max_size)
    
    def add_tick(self, tick):
        """Add tick. If full, oldest is automatically dropped."""
        self.buffer.append(tick)
        
        if len(self.buffer) == self.buffer.maxlen:
            # Buffer full, processing can't keep up
            logging.warning("Buffer full, dropping old data")
    
    def get_latest(self):
        """Always process latest, not oldest."""
        if self.buffer:
            return self.buffer[-1]
        return None
```

### Key Principle

**Process latest data, drop old data. Don't queue indefinitely.**

---

## Part 5: State Machines for Orders

### Order Lifecycle

```
    ┌─ SUBMITTED
    │     │
    │     ├─ PARTIALLY_FILLED
    │     │     │
    │     │     └─ FILLED
    │     │
    │     └─ CANCELLED
    │
    └─ REJECTED
```

### Implementation

```python
from enum import Enum

class OrderState(Enum):
    SUBMITTED = 1
    PARTIALLY_FILLED = 2
    FILLED = 3
    CANCELLED = 4
    REJECTED = 5

class Order:
    def __init__(self, order_id, qty, price):
        self.order_id = order_id
        self.qty = qty
        self.price = price
        self.state = OrderState.SUBMITTED
        self.filled_qty = 0
    
    def on_partial_fill(self, fill_qty):
        self.filled_qty += fill_qty
        if self.filled_qty < self.qty:
            self.state = OrderState.PARTIALLY_FILLED
        elif self.filled_qty == self.qty:
            self.state = OrderState.FILLED
    
    def on_cancel(self):
        self.state = OrderState.CANCELLED
    
    def on_reject(self):
        self.state = OrderState.REJECTED
    
    def is_complete(self):
        return self.state in (OrderState.FILLED, OrderState.CANCELLED, OrderState.REJECTED)
```

---

## Part 6: Risk Controls

### Position Limits

```python
class RiskMonitor:
    def __init__(self, max_position=10000, max_loss_per_day=10000):
        self.max_position = max_position
        self.max_loss_per_day = max_loss_per_day
        self.current_position = 0
        self.daily_pnl = 0
    
    def check_order_feasibility(self, order_qty):
        """Can we submit this order?"""
        
        # Check position limit
        new_position = self.current_position + order_qty
        if abs(new_position) > self.max_position:
            return False  # Would exceed position limit
        
        # Check daily loss limit
        if self.daily_pnl < -self.max_loss_per_day:
            return False  # Hit daily loss limit
        
        return True
    
    def on_trade(self, price, qty):
        """Update portfolio after fill."""
        self.current_position += qty
        pnl = -price * qty  # Realized P&L from entry
        self.daily_pnl += pnl
```

### Liquidity Checks

```python
def check_liquidity(order_qty, bid_size, ask_size):
    """Can we get filled without massive slippage?"""
    
    # Rule: Don't order more than 10% of displayed liquidity
    available_liquidity = bid_size if order_qty < 0 else ask_size
    
    if order_qty > 0.1 * available_liquidity:
        return False  # Not enough liquidity
    
    return True
```

---

## Part 7: Latency Profiling

### Measuring Latency

```python
import time

def profile_signal_generation(ticks):
    """Measure where time is spent."""
    
    for tick in ticks:
        # Feature computation
        t0 = time.perf_counter_ns()
        features = compute_features(tick)
        t_features = time.perf_counter_ns() - t0
        
        # Signal generation
        t0 = time.perf_counter_ns()
        signal = model.predict(features)
        t_signal = time.perf_counter_ns() - t0
        
        # Order sending
        t0 = time.perf_counter_ns()
        order = format_order(signal)
        send_order(order)
        t_send = time.perf_counter_ns() - t0
        
        # Log percentiles
        if len(ticks) % 1000 == 0:
            print(f"Features: {t_features/1000:.1f}μs")
            print(f"Signal: {t_signal/1000:.1f}μs")
            print(f"Send: {t_send/1000:.1f}μs")
```

### Optimization Targets

```
Acceptable latencies (microseconds):
- Feature computation: < 10 μs
- Signal generation: < 100 μs
- Order serialization: < 50 μs
- Network send: < 200 μs
- Total: < 500 μs
```

If you're over budget:
1. Profile to find bottleneck
2. Use faster algorithms (vectorized, pre-computed)
3. Use compiled code (Cython, C++)
4. Reduce feature complexity

---

## Part 8: System Design Example

### Complete Mini-System

```python
import asyncio
import numpy as np
from collections import deque

class MiniTradingSystem:
    def __init__(self):
        self.market_buffer = deque(maxlen=100)
        self.current_position = 0
        self.daily_pnl = 0
        self.max_position = 1000
    
    async def market_data_stream(self):
        """Simulate market data."""
        for i in range(1000):
            tick = {
                'price': 150 + np.cumsum([np.random.normal(0, 0.01)])[0],
                'bid_size': np.random.randint(100, 2000),
                'ask_size': np.random.randint(100, 2000),
            }
            self.market_buffer.append(tick)
            await asyncio.sleep(0.001)  # 1ms between ticks
    
    def compute_signal(self):
        """Generate signal from latest tick."""
        if not self.market_buffer:
            return 0
        
        latest = self.market_buffer[-1]
        imbalance = (latest['bid_size'] - latest['ask_size']) / (latest['bid_size'] + latest['ask_size'])
        
        if imbalance > 0.2:
            return 1
        elif imbalance < -0.2:
            return -1
        else:
            return 0
    
    def check_risk(self, order_qty):
        """Can we trade this much?"""
        if abs(self.current_position + order_qty) > self.max_position:
            return False
        return True
    
    async def trading_loop(self):
        """Main loop."""
        while len(self.market_buffer) < 999:
            signal = self.compute_signal()
            
            if signal != 0:
                order_qty = signal * 100
                
                if self.check_risk(order_qty):
                    # Simulate execution (in real system, send to exchange)
                    fill_price = self.market_buffer[-1]['price']
                    self.current_position += order_qty
                    self.daily_pnl -= fill_price * order_qty
                    print(f"Traded: qty={order_qty}, pos={self.current_position}, pnl={self.daily_pnl:.2f}")
            
            await asyncio.sleep(0.001)
    
    async def run(self):
        """Run system."""
        await asyncio.gather(
            self.market_data_stream(),
            self.trading_loop()
        )
        print(f"Final P&L: {self.daily_pnl:.2f}")

# Run
# asyncio.run(MiniTradingSystem().run())
```

---

## Part 9: Key Takeaways

### ✅ Core Concepts
1. **Layered architecture** separates concerns (network, signals, risk)
2. **Event-driven loops** handle concurrent data/orders
3. **Latency budgets** force efficient implementations
4. **Backpressure** = drop old data, process latest
5. **State machines** track order lifecycle reliably
6. **Risk controls** prevent catastrophic losses

### ❌ Common Mistakes
1. ~~Synchronous network I/O~~ (Use async)
2. ~~Indefinite data queuing~~ (Drop old data)
3. ~~No risk limits~~ (Add circuit breakers)
4. ~~Ignoring latency~~ (Measure and optimize)
5. ~~Single-threaded design~~ (Use async for concurrency)

---

## Next Steps

✅ Understand layered architecture
✅ Know event-driven event loops
✅ Familiar with latency optimization
✅ Can design a scalable trading system

**Next:** [06_implementation.md](06_implementation.md)

---

## References

- **Cartea et al. (2015):** Ch. 5 (Algorithmic Implementation)
- **Nanex White Papers:** https://www.nanex.net (architecture insights)

*Now let's build the actual code...*
