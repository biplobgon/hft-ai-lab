# ✅ HFT AI Lab — Getting Started Checklist

## First-Time Setup (15 min)

- [ ] **Clone repository**
  ```bash
  git clone https://github.com/yourusername/hft-ai-lab.git
  cd hft-ai-lab
  ```

- [ ] **Read master guide** (5 min)
  - Open [`.instructions.md`](.instructions.md)
  - Understand 8-module architecture
  - Review coding standards

- [ ] **Setup Python environment** (5 min)
  ```bash
  python -m venv venv
  source venv/bin/activate
  pip install -r requirements.txt
  ```

- [ ] **Verify installation** (3 min)
  ```bash
  pytest tests/ -v --tb=short
  ```

---

## First Week Tasks

### Day 1: Understand the Architecture

- [ ] Read [`.instructions.md`](.instructions.md) (master project guide)
- [ ] Review `README.md` (project overview)
- [ ] Skim each module's `SKILL.md` file (domain knowledge)
- [ ] Walk repo structure (`tree -L 2`)

**Time: 60 min**

### Day 2: Market Microstructure Fundamentals

- [ ] Read [`01_market_microstructure/SKILL.md`](01_market_microstructure/SKILL.md)
- [ ] Understand: order book, bid-ask spread, market impact
- [ ] Review concepts: Kyle's lambda, effective spread, queue imbalance
- [ ] Explore sample data structure (if available)

**Time: 90 min**

### Day 3: Feature Engineering

- [ ] Read [`02_feature_engineering/SKILL.md`](02_feature_engineering/SKILL.md)
- [ ] Understand: stateless vs. stateful features, normalization
- [ ] Review feature categories: orderbook, OHLCV, microstructure, technical
- [ ] Run example: `python 02_feature_engineering/orderbook_features.py`

**Time: 90 min**

### Day 4: Alpha Research & Signals

- [ ] Read [`03_alpha_research/SKILL.md`](03_alpha_research/SKILL.md)
- [ ] Understand: signal definition, direction + confidence + reasoning
- [ ] Review sub-modules: pairs trading, momentum, ML signals
- [ ] Study: signal validation (train/test splits, out-of-sample)

**Time: 120 min**

### Day 5: Backtesting Engine

- [ ] Read [`04_backtesting/SKILL.md`](04_backtesting/SKILL.md)
- [ ] Understand: event loop, look-ahead bias prevention
- [ ] Review: transaction costs, performance metrics, walk-forward validation
- [ ] Run example: `python 04_backtesting/backtest_runner.py --config configs/strategy_config.yaml`

**Time: 120 min**

---

## Common Starting Points

### "I want to add a new trading signal"

1. Choose your signal type: pairs trading? momentum? ML?
2. Read relevant section in [`03_alpha_research/SKILL.md`](03_alpha_research/SKILL.md)
3. Create signal class following pattern from SKILL.md
4. Write unit tests in `tests/test_signals.py`
5. Backtest using `backtest_runner.py`
6. Submit PR with backtest results + Sharpe ratio

### "I want to build an ML model"

1. Read [`05_ml_models/SKILL.md`](05_ml_models/SKILL.md)
2. Choose model type: XGBoost? LSTM? Transformer?
3. Implement in appropriate subdirectory
4. Train on historical data (with walk-forward validation)
5. Test inference latency (must be < 10 ms)
6. Add to backtesting pipeline

### "I want to improve execution"

1. Read [`07_execution/SKILL.md`](07_execution/SKILL.md)
2. Identify latency bottleneck (use py-spy profiling)
3. Implement improvement (TWAP, VWAP, smart routing)
4. Benchmark: before/after latency percentiles
5. Validate no fill quality degradation

### "I want to enhance risk management"

1. Read [`06_risk_management/SKILL.md`](06_risk_management/SKILL.md)
2. Choose component: position sizing? VaR? Greeks?
3. Implement new risk metric or control
4. Test edge cases (gaps, circuit breakers, tail events)
5. Document risk limit assumptions

---

## Key Files to Know

| File | Purpose | Read When |
|------|---------|-----------|
| [`.instructions.md`](.instructions.md) | Master LLM guide | Starting, confused |
| [`README.md`](README.md) | Project overview | First time |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | Dev guidelines | Before committing |
| [`DEVELOPMENT.md`](DEVELOPMENT.md) | Developer handbook | Common tasks |
| Module `SKILL.md` | Domain knowledge | Working in that module |
| `configs/strategy_config.yaml` | Strategy parameters | Running backtest |
| `configs/risk_config.yaml` | Risk limits | Setting risk policy |

---

## Testing & Quality Checklist

Before submitting a PR:

- [ ] Tests pass: `pytest tests/ -v`
- [ ] Coverage OK: `pytest --cov=hft_ai_lab` (target: >80%)
- [ ] Code formatted: `black . --line-length=100`
- [ ] No linting issues: `flake8 .`
- [ ] Type hints complete: `mypy .` (allows failures)
- [ ] Docstrings added (Google style)
- [ ] Backtest validates strategy (Sharpe > 1.0 minimum)
- [ ] No look-ahead bias (critical!)
- [ ] Documentation updated (README, DEVELOPMENT.md, etc.)

---

## Useful Commands

```bash
# Development
make help                    # Show all make targets
make install-dev            # Install dev dependencies
make format                  # Format code with black
make test                    # Run tests + coverage

# Profiling
py-spy record -o prof.svg -- python my_script.py   # CPU profile
python -m memory_profiler my_script.py              # Memory profile

# Testing
pytest tests/test_features.py -v                    # Specific test file
pytest tests/ -k "test_name" -v                     # Specific test
pytest tests/ --cov=hft_ai_lab --cov-report=html   # Coverage report

# Backtesting
python 04_backtesting/backtest_runner.py --config configs/strategy_config.yaml
```

---

## Performance Benchmarks (Targets)

| Component | Target | Acceptable |
|-----------|--------|-----------|
| Feature computation | <10 μs | <50 μs |
| Signal generation | <100 μs | <500 μs |
| Order submission | <500 μs | <1 ms |
| Backtest 10 years | <60 sec | <5 min |

---

## Debugging Tips

### Backtest not producing trades?
```python
# Add debug logging
logging.basicConfig(level=logging.DEBUG)
# Check: signal confidence > 0? Order submission working? Prices valid?
```

### Signal Sharpe ratio too low?
- Check feature stability (plot over time)
- Verify no look-ahead bias
- Try different hyperparameters
- Add more training data

### Latency too high?
- Profile with py-spy to find bottleneck
- Check data I/O (Parquet read speed)
- Optimize feature vectorization (NumPy operations)
- Consider Cython/Numba for tight loops

---

## Resources

- **Academic papers:** See references in each module's SKILL.md
- **API docs:** Check `01-08_*_modules/__init__.py` for imports
- **Examples:** Jupyter notebooks in `notebooks/`
- **Issues:** GitHub Issues for bugs, questions

---

## Next Steps

1. **Pick a module** based on your interest (see "Starting Points" above)
2. **Read the SKILL.md** for that module thoroughly
3. **Study example code** in module directory
4. **Write a simple feature/signal** following patterns
5. **Write unit tests** to validate behavior
6. **Backtest if applicable** to show effectiveness
7. **Submit PR** with clear description + results

---

## Questions?

- 📖 Check [`.instructions.md`](.instructions.md) and module SKILL.md files
- 💬 Open GitHub Discussion or Issue
- 🔍 Search existing Issues for similar problems
- 📧 Contact maintainers

---

**Welcome to the lab! ⚡** 

*Remember: Rigor now, confidence later. Always backtest with realistic assumptions.*
