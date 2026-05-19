---
name: Real-Time Data Infrastructure
description: SKILL — WebSocket feeds, tick normalization, data storage (Parquet/HDF5), synthetic data generation
module: 08_data_infrastructure
---

# 🔗 SKILL — Real-Time Data Infrastructure

## Overview
Data infrastructure is the **nervous system** of HFT. This module handles:
- **Live WebSocket consumption** (Binance, Alpaca, Polygon, Kraken)
- **Tick normalization** (standardize schema across venues)
- **Efficient storage** (Parquet for analytics, HDF5 for time-series)
- **Synthetic data** (Hawkes process LOB simulation)

**Latency principle:** Data ingestion must be **async** (non-blocking). If data feed blocks, everything upstream blocks.

---

## WebSocket Consumer Architecture

### Async Event Loop
```python
import asyncio
import websockets
import json

class WebSocketConsumer:
    def __init__(self, symbols: List[str], handler_callback):
        self.symbols = symbols
        self.handler = handler_callback
        self.running = False
    
    async def consume_feed(self, uri: str):
        """Connect to WebSocket and stream ticks."""
        async with websockets.connect(uri) as ws:
            # Subscribe to symbols
            subscribe_msg = {
                'action': 'subscribe',
                'params': {'symbols': self.symbols}
            }
            await ws.send(json.dumps(subscribe_msg))
            
            # Consume messages
            while self.running:
                try:
                    message = await ws.recv()
                    tick = self._parse_message(message)
                    
                    # Non-blocking callback
                    await self.handler(tick)
                
                except asyncio.TimeoutError:
                    logging.warning("Feed timeout, reconnecting...")
                    await asyncio.sleep(5)
                    break
                except Exception as e:
                    logging.error(f"Feed error: {e}")
    
    def _parse_message(self, message: str) -> Dict:
        """Parse exchange-specific message format."""
        data = json.loads(message)
        return data
    
    async def start(self, uri: str):
        self.running = True
        await self.consume_feed(uri)
    
    async def stop(self):
        self.running = False
```

### Binance L2 Example
```python
class BinanceL2Consumer(WebSocketConsumer):
    def _parse_message(self, message: str) -> Dict:
        """Parse Binance depth snapshot."""
        data = json.loads(message)
        
        if data.get('e') == 'depthUpdate':
            bids = {float(p): float(q) for p, q in data['b']}
            asks = {float(p): float(q) for p, q in data['a']}
            
            return {
                'ts_ns': data['E'] * 1e6,  # ms to ns
                'symbol': data['s'],
                'bids': bids,
                'asks': asks,
            }
        
        return None
```

---

## Tick Normalization

### Standard Schema
```python
@dataclass
class NormalizedTick:
    """Universal tick schema across all exchanges."""
    ts_ns: int              # Nanosecond timestamp
    ts_ns_exchange: int     # Exchange-reported time (for latency calc)
    symbol: str             # Standard symbol (e.g., 'AAPL')
    source: str             # Exchange ('NASDAQ', 'NYSE', 'BINANCE')
    
    # Quote
    bid: float
    ask: float
    bid_size: float
    ask_size: float
    
    # Trade
    last_trade_price: float = None
    last_trade_qty: float = None
    last_trade_time_ns: int = None
    
    # LOB snapshot (optional)
    bid_levels: Dict[float, float] = None  # price -> size
    ask_levels: Dict[float, float] = None
    
    def get_mid_price(self) -> float:
        return (self.bid + self.ask) / 2.0
    
    def get_spread_bps(self) -> float:
        mid = self.get_mid_price()
        return (self.ask - self.bid) / mid * 10000
    
    def get_exchange_latency_us(self) -> float:
        """Estimate latency: now - exchange timestamp."""
        now_ns = time.time_ns()
        return (now_ns - self.ts_ns_exchange) / 1000
```

### Normalization Function
```python
def normalize_binance_tick(raw_binance_data: Dict) -> NormalizedTick:
    """Convert Binance-specific format to standard schema."""
    bids = raw_binance_data['bids']
    asks = raw_binance_data['asks']
    
    # Get best bid/ask
    best_bid = float(bids[0][0]) if bids else None
    best_ask = float(asks[0][0]) if asks else None
    bid_size = float(bids[0][1]) if bids else 0
    ask_size = float(asks[0][1]) if asks else 0
    
    return NormalizedTick(
        ts_ns=raw_binance_data['ts_ns'],
        ts_ns_exchange=raw_binance_data['ts_exchange'],
        symbol=raw_binance_data['symbol'],
        source='BINANCE',
        bid=best_bid,
        ask=best_ask,
        bid_size=bid_size,
        ask_size=ask_size,
    )
```

---

## Data Storage

### Parquet (Analytics-Friendly)
```python
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

class ParquetDataStore:
    def __init__(self, base_path: str):
        self.base_path = base_path
    
    def write_day(self, ticks: List[NormalizedTick], 
                  date: str, symbol: str):
        """Write 1 day of ticks to Parquet (partitioned)."""
        df = pd.DataFrame([asdict(t) for t in ticks])
        
        # Partition by date and symbol
        partition_path = f"{self.base_path}/date={date}/symbol={symbol}"
        os.makedirs(partition_path, exist_ok=True)
        
        file_path = f"{partition_path}/data.parquet"
        df.to_parquet(file_path, engine='pyarrow', compression='snappy')
    
    def read_symbol_range(self, symbol: str, 
                         start_date: str, end_date: str) -> pd.DataFrame:
        """Read all data for symbol in date range."""
        import glob
        
        pattern = f"{self.base_path}/date=*/symbol={symbol}/data.parquet"
        files = sorted(glob.glob(pattern))
        
        dfs = [pd.read_parquet(f) for f in files]
        return pd.concat(dfs, ignore_index=True)
```

### HDF5 (Time-Series-Friendly)
```python
import h5py

class HDF5DataStore:
    def __init__(self, file_path: str):
        self.file_path = file_path
    
    def write_ticks(self, ticks: List[NormalizedTick], 
                    symbol: str):
        """Append ticks to HDF5 (fast sequential reads)."""
        with h5py.File(self.file_path, 'a') as f:
            if symbol not in f:
                f.create_dataset(
                    symbol,
                    data=np.array([(
                        t.ts_ns, t.bid, t.ask, t.bid_size, t.ask_size
                    ) for t in ticks]),
                    dtype=[
                        ('ts_ns', np.int64),
                        ('bid', np.float32),
                        ('ask', np.float32),
                        ('bid_size', np.float32),
                        ('ask_size', np.float32),
                    ],
                    maxshape=(None,),  # Allow growth
                    chunks=True
                )
            else:
                # Append
                dataset = f[symbol]
                old_len = len(dataset)
                dataset.resize(old_len + len(ticks), axis=0)
                dataset[old_len:] = [(
                    t.ts_ns, t.bid, t.ask, t.bid_size, t.ask_size
                ) for t in ticks]
    
    def read_ticks(self, symbol: str) -> np.ndarray:
        """Read all ticks for symbol."""
        with h5py.File(self.file_path, 'r') as f:
            return f[symbol][:]
```

---

## Synthetic Data Generation

### Hawkes Process (Realistic LOB Simulation)
```python
import numpy as np
from scipy.special import factorial

class HawkesLOBSimulator:
    """Generate synthetic LOB data via Hawkes process."""
    
    def __init__(self, base_rate: float = 0.1,
                 alpha: float = 0.05, beta: float = 2.0):
        self.base_rate = base_rate  # λ_0: baseline event rate
        self.alpha = alpha           # α: self-excitation coefficient
        self.beta = beta             # β: decay rate
        self.events = []
    
    def simulate_ticks(self, n_ticks: int = 10000,
                      start_price: float = 100.0,
                      volatility: float = 0.01) -> List[NormalizedTick]:
        """Generate synthetic tick sequence."""
        t = 0
        ticks = []
        
        while len(ticks) < n_ticks:
            # Intensity: λ(t) = λ_0 + α * Σ exp(-β * (t - t_i))
            intensity = self.base_rate
            for event_time in self.events:
                intensity += self.alpha * np.exp(-self.beta * (t - event_time))
            
            # Poisson arrival
            dt = -np.log(np.random.uniform()) / intensity
            t += dt
            self.events.append(t)
            
            # Generate tick
            # Midprice random walk
            price_shock = np.random.normal(0, volatility)
            mid_price = start_price * np.exp(price_shock)
            
            # Quote (simplistic)
            spread = 0.01
            bid = mid_price - spread / 2
            ask = mid_price + spread / 2
            
            tick = NormalizedTick(
                ts_ns=int(t * 1e9),
                ts_ns_exchange=int(t * 1e9),
                symbol='SYN_TEST',
                source='SYNTHETIC',
                bid=bid,
                ask=ask,
                bid_size=np.random.lognormal(5, 1),
                ask_size=np.random.lognormal(5, 1),
            )
            ticks.append(tick)
        
        return ticks
```

---

## Backpressure & Flow Control

```python
import asyncio
from collections import deque

class TickBuffer:
    def __init__(self, max_size: int = 10000):
        self.buffer = deque(maxlen=max_size)
        self.lock = asyncio.Lock()
    
    async def put(self, tick: NormalizedTick):
        """Add tick (blocks if buffer full)."""
        while len(self.buffer) >= self.buffer.maxlen:
            await asyncio.sleep(0.001)  # Backpressure
        
        async with self.lock:
            self.buffer.append(tick)
    
    async def get_batch(self, batch_size: int = 100):
        """Get batch of ticks (wait if not enough)."""
        while len(self.buffer) < batch_size:
            await asyncio.sleep(0.001)
        
        async with self.lock:
            batch = [self.buffer.popleft() for _ in range(batch_size)]
        
        return batch
```

---

## Monitoring Data Quality

```python
class DataQualityMonitor:
    def __init__(self):
        self.stats = {
            'total_ticks': 0,
            'missing_ticks': 0,
            'stale_quotes': 0,
            'outlier_spreads': 0,
        }
    
    def check_tick(self, tick: NormalizedTick) -> bool:
        """Validate tick quality."""
        self.stats['total_ticks'] += 1
        
        # Check for stale data
        latency_us = tick.get_exchange_latency_us()
        if latency_us > 10000:  # > 10 ms
            self.stats['stale_quotes'] += 1
            return False
        
        # Check for outlier spreads
        spread_bps = tick.get_spread_bps()
        if spread_bps > 100:  # > 1% spread
            self.stats['outlier_spreads'] += 1
            return False
        
        # Sanity check: bid < ask
        if tick.bid >= tick.ask:
            logging.warning(f"Inverted quote: {tick.bid} >= {tick.ask}")
            return False
        
        return True
    
    def get_report(self) -> str:
        total = self.stats['total_ticks']
        quality_pct = (1 - (self.stats['stale_quotes'] + self.stats['outlier_spreads']) / total) * 100
        
        return f"""
        Data Quality Report:
        - Total ticks: {total}
        - Stale quotes: {self.stats['stale_quotes']} ({self.stats['stale_quotes']/total*100:.2f}%)
        - Outlier spreads: {self.stats['outlier_spreads']} ({self.stats['outlier_spreads']/total*100:.2f}%)
        - Overall quality: {quality_pct:.1f}%
        """
```

---

## Common Data Infrastructure Pitfalls

❌ **Synchronous data feed** → Blocks signal generation  
✅ Use async/await for non-blocking I/O

❌ **No backpressure handling** → Memory blowup if downstream slow  
✅ Implement bounded buffers

❌ **Mixing raw + normalized data** → Inconsistent feature computation  
✅ Always normalize immediately

❌ **No data quality checks** → Garbage in, garbage out  
✅ Monitor staleness, spreads, quote inversions

❌ **No replay capability** → Can't backtest  
✅ Always persist normalized ticks to disk

---

## References

- **WebSocket protocol:** RFC 6455
- **Parquet format:** https://parquet.apache.org
- **HDF5 format:** https://www.hdfgroup.org/solutions/hdf5/
- **Hawkes process:** Hawkes (1971), Point processes in the plane
