# HFT AI Lab — Development Guide

## Quick Navigation

| Need Help With? | See | Location |
|---|---|---|
| **Project overview** | `.instructions.md` | Root |
| **Market microstructure** | `SKILL.md` | `01_market_microstructure/` |
| **Feature engineering** | `SKILL.md` | `02_feature_engineering/` |
| **Alpha research** | `SKILL.md` | `03_alpha_research/` |
| **Backtesting** | `SKILL.md` | `04_backtesting/` |
| **ML models** | `SKILL.md` | `05_ml_models/` |
| **Risk management** | `SKILL.md` | `06_risk_management/` |
| **Execution** | `SKILL.md` | `07_execution/` |
| **Data infrastructure** | `SKILL.md` | `08_data_infrastructure/` |
| **Contributing** | `CONTRIBUTING.md` | Root |

## Environment Setup

```bash
# 1. Clone repo
git clone https://github.com/yourusername/hft-ai-lab.git
cd hft-ai-lab

# 2. Create virtualenv
python -m venv venv
source venv/bin/activate  # Unix/macOS
# or: venv\Scripts\activate  # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. (Optional) Install dev tools
pip install -e ".[dev]"

# 5. Run tests to verify setup
pytest tests/ -v
```

## Common Tasks

### Add a New Trading Signal

```
1. Choose sub-module in 03_alpha_research/ (stat_arb, momentum, or ml_signals)
2. Implement signal class following SKILL.md pattern
3. Add unit tests in tests/test_signals.py
4. Update README with signal description
5. Create example in notebooks/
```

### Backtest a Strategy

```bash
# Configure strategy
vim configs/strategy_config.yaml

# Run backtest
python 04_backtesting/backtest_runner.py --config configs/strategy_config.yaml

# View results
cat results/backtest_tearsheet.csv
```

### Profile Performance

```bash
# CPU profiling
py-spy record -o profile.svg -- python 02_feature_engineering/orderbook_features.py

# Memory profiling
python -m memory_profiler 08_data_infrastructure/websocket_feed.py

# Latency benchmarking
python 07_execution/latency_benchmark.py
```

### Run Tests

```bash
# All tests
pytest tests/ -v

# Specific module
pytest tests/test_features.py -v

# With coverage
pytest tests/ --cov=hft_ai_lab --cov-report=html

# Watch mode (requires pytest-watch)
ptw tests/
```

## Key Files

- **`.instructions.md`** — Master project guide (start here)
- **`README.md`** — Project overview and quickstart
- **`setup.py`** — Package configuration
- **`requirements.txt`** — Dependencies
- **`.github/workflows/ci.yml`** — CI/CD pipeline
- **`configs/*.yaml`** — Strategy and risk configurations

## Project Structure

```
hft-ai-lab/
├── 01-08_modules/        # 8 core modules (self-contained)
├── notebooks/            # Jupyter notebooks (EDA, examples)
├── tests/                # Unit & integration tests
├── configs/              # Strategy & risk configs
├── .github/workflows/    # CI/CD (GitHub Actions)
├── .instructions.md      # Master LLM guide
├── README.md             # Project overview
├── setup.py              # Package config
└── requirements.txt      # Dependencies
```

## Workflow Tips

### 1. Use SKILL.md Files

Each module has a **SKILL.md** file with domain-specific guidance:

```bash
# Read before working on that module
cat 01_market_microstructure/SKILL.md
```

### 2. Follow Conventions

- **Timestamps:** Always nanosecond precision (`ts_ns`)
- **Prices:** Store as float; document precision
- **Signals:** Integer direction (-1, 0, 1) + confidence [0, 1]
- **Styles:** Run `black .` before committing

### 3. Test Early, Test Often

```python
# Example test pattern
def test_feature_normalization():
    """Features should be normalized."""
    feat = compute_feature(bid=100, ask=101, ...)
    assert 0 <= feat <= 1
```

### 4. Document Latency

Every latency-critical function should report:

```python
def fast_computation():
    """
    Compute something fast.
    
    Latency: ~10 μs per call (measured on 3.11/x86_64)
    Memory: ~1 KB per call
    """
    pass
```

### 5. Use Config Files

Never hardcode parameters:

```python
# ✅ Good
config = load_yaml('configs/strategy_config.yaml')
signal = PairsSignal(config['z_score_entry'])

# ❌ Bad
signal = PairsSignal(2.0)  # Magic number
```

## Debugging Tips

### Backtest Lookahead Bias

```python
# Check: does feature use only past data?
assert feature_ts <= signal_ts, "Look-ahead bias detected!"
```

### Signal Not Firing

```python
# Log intermediate values
logging.debug(f"Queue imbalance: {imbalance:.3f}, threshold: {self.threshold}")
logging.debug(f"Signal: direction={direction}, confidence={confidence}")
```

### Performance Bottlenecks

```bash
# Profile code
python -m cProfile -s cumtime backtest_runner.py

# Find slowest functions
py-spy top -- python backtest_runner.py
```

## CI/CD Pipeline

Runs on every push/PR:
- ✅ Unit tests (Python 3.11, 3.12)
- ✅ Code formatting (black)
- ✅ Linting (flake8, pylint)
- ✅ Type checking (mypy)
- ✅ Coverage reporting
- ✅ Benchmarks (on main branch)

View results: GitHub Actions tab

## Resources

- **Backtest validation:** See [CONTRIBUTING.md](CONTRIBUTING.md#4-pull-request-checklist)
- **Performance targets:** See [.instructions.md](.instructions.md#common-workflows)
- **Academic references:** See module SKILL.md files

## Questions / Issues

1. **Check existing docs first** (SKILL.md, .instructions.md, README.md)
2. **Search GitHub Issues** for similar problems
3. **Open new issue** with:
   - What you're trying to do
   - What error you got
   - Minimal reproducible example
   - Python version, OS

---

**Happy coding!** ⚡

*Remember: Speed matters, but correctness matters more. Always backtest with realistic assumptions.*
