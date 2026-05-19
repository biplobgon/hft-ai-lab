# ⚡ hft-ai-lab

> **Production-grade HFT research lab: from raw tick data to live alpha signals — market microstructure, ML models, and low-latency execution in one repo.**

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![CI](https://github.com/yourusername/hft-ai-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/yourusername/hft-ai-lab/actions)

---

## About

Built by a data scientist transitioning from **automotive warranty analytics (Ford Motor Company)** into quantitative HFT trading. This repo demonstrates production-quality skills across the full HFT stack: market microstructure, feature engineering, alpha research, ML signal generation, backtesting, risk management, and order execution.

Each module is self-contained, documented, and designed to showcase readiness for roles at HFT firms (Citadel, Jane Street, Two Sigma, Jump Trading, IMC, Optiver, Virtu, DRW, etc.).

---

## Repo Structure

```
hft-ai-lab/
├── 01_market_microstructure/       # Order book reconstruction & tick data analysis
│   ├── order_book_reconstruction.py
│   ├── bid_ask_spread_analysis.py
│   ├── market_impact_model.py
│   └── tick_data_eda.ipynb
│
├── 02_feature_engineering/         # Signals extracted from raw tick/L2 data
│   ├── orderbook_features.py       # Queue imbalance, depth ratio, spread features
│   ├── ohlcv_features.py           # VWAP, price velocity, realized vol
│   ├── microstructure_features.py  # Kyle's lambda, Amihud illiquidity, Roll spread
│   └── technical_indicators.py     # RSI, Bollinger, MACD for HFT context
│
├── 03_alpha_research/              # Strategy signal generation & validation
│   ├── stat_arb/
│   │   ├── pairs_trading.py        # Cointegration-based pairs, Kalman filter spread
│   │   └── cointegration_test.py   # Engle-Granger & Johansen tests
│   ├── momentum/
│   │   ├── momentum_signal.py      # Short-horizon momentum (ms to seconds)
│   │   └── mean_reversion.py       # Mean-reversion on LOB imbalance
│   └── ml_signals/
│       ├── xgboost_signal.py       # Gradient boosting mid-price direction
│       └── lstm_signal.py          # LSTM sequence model for tick patterns
│
├── 04_backtesting/                 # Event-driven backtesting engine
│   ├── engine/
│   │   ├── event_driven_engine.py  # Core event loop: MarketEvent, SignalEvent, OrderEvent
│   │   ├── portfolio.py            # Position tracking, P&L, drawdown
│   │   └── data_handler.py         # Tick-by-tick replay from Parquet/HDF5
│   ├── transaction_cost_model.py   # Spread cost, market impact, rebates
│   ├── performance_metrics.py      # Sharpe, Sortino, Calmar, hit rate, turnover
│   └── backtest_runner.py          # CLI entry point with config
│
├── 05_ml_models/                   # Production ML models for HFT
│   ├── price_direction/
│   │   ├── gradient_boost.py       # XGBoost / LightGBM on LOB snapshots
│   │   ├── lstm_model.py           # PyTorch LSTM for sequential tick data
│   │   └── transformer_model.py    # Attention-based tick sequence model
│   ├── regime_detection/
│   │   ├── hmm_regime.py           # Hidden Markov Model for market regimes
│   │   └── changepoint_detection.py# BOCPD for volatility regime shifts
│   └── rl_execution/
│       ├── dqn_execution.py        # DQN agent for optimal order placement
│       └── env_market.py           # OpenAI Gym-style market environment
│
├── 06_risk_management/             # Real-time risk & position controls
│   ├── position_sizing.py          # Kelly criterion, volatility targeting
│   ├── var_calculator.py           # Parametric & historical VaR, CVaR
│   ├── real_time_risk_monitor.py   # Live P&L limits, drawdown breakers
│   └── greeks_calculator.py        # Delta/gamma/vega for options strategies
│
├── 07_execution/                   # Order routing & execution algorithms
│   ├── order_router.py             # FIX-style order lifecycle management
│   ├── twap_vwap.py                # TWAP / VWAP execution schedulers
│   ├── latency_benchmark.py        # Microsecond-level latency profiling
│   └── smart_order_routing.py      # Multi-venue routing logic
│
├── 08_data_infrastructure/         # Real-time data pipelines
│   ├── websocket_feed.py           # Binance/Alpaca/Polygon WebSocket consumer
│   ├── tick_data_processor.py      # Real-time L2 tick normalizer
│   ├── data_store.py               # Parquet/HDF5/Redis write strategies
│   └── synthetic_data_gen.py       # Hawkes process & LOB simulation
│
├── notebooks/                      # Exploratory analysis & presentations
│   ├── 01_microstructure_eda.ipynb
│   ├── 02_feature_importance.ipynb
│   ├── 03_alpha_decay_analysis.ipynb
│   └── 04_backtest_tearsheet.ipynb
│
├── tests/                          # Unit & integration tests
│   ├── test_order_book.py
│   ├── test_features.py
│   ├── test_backtest_engine.py
│   └── test_risk_limits.py
│
├── configs/
│   ├── strategy_config.yaml
│   └── risk_config.yaml
│
├── .github/workflows/ci.yml        # GitHub Actions CI pipeline
├── requirements.txt
├── setup.py
└── README.md
```

---

## Module Highlights

### 01 — Market Microstructure
- Level 2 order book reconstruction from raw FIX/WebSocket feeds
- Bid-ask spread decomposition (Roll model, adverse selection component)
- Kyle's lambda price impact estimation
- Intraday volatility patterns (Andersen-Bollerslev U-shape analysis)

### 02 — Feature Engineering
- Queue imbalance at multiple depth levels (key predictor for short-term direction)
- Realized variance, bipower variation (robust to jumps)
- Weighted mid-price, microprice calculation
- Volume clock vs. time clock feature construction

### 03 — Alpha Research
- **Pairs trading**: Kalman filter dynamic hedge ratio, Engle-Granger cointegration, z-score entry/exit
- **Momentum**: Cross-sectional short-horizon momentum on 1-second bars
- **Mean reversion**: LOB imbalance reversion signal
- **ML signals**: LightGBM trained on microstructure features, SHAP attribution

### 04 — Backtesting Engine
- True event-driven architecture (no look-ahead bias by design)
- Realistic transaction cost model: half-spread + market impact + exchange fees
- Walk-forward validation with purged cross-validation (no data leakage)
- Full tearsheet: Sharpe, Calmar, max drawdown, hit rate, turnover, capacity

### 05 — ML Models
- **XGBoost/LightGBM**: LOB snapshot → 5-class mid-price movement prediction
- **LSTM**: Sequence of order book states → next-tick direction
- **Transformer**: Self-attention on tick sequences for pattern recognition
- **HMM Regime Detection**: Bullish/bearish/choppy market state labeling
- **RL Execution (DQN)**: Agent learns to minimize market impact during order execution

### 06 — Risk Management
- Kelly criterion position sizing with fractional Kelly for drawdown control
- Real-time VaR (parametric + 252-day historical window)
- Hard stop-loss limits with automatic order cancellation hooks
- Correlation-adjusted portfolio risk

### 07 — Execution
- TWAP/VWAP execution with participation-rate scheduling
- Latency profiling down to microsecond with `perf_counter_ns`
- Order state machine: New → Acknowledged → Partially Filled → Filled / Cancelled
- Smart order routing across simulated venues

### 08 — Data Infrastructure
- Async WebSocket consumers for Binance, Alpaca, Polygon.io
- Normalized tick schema: `{ts_ns, symbol, bid, ask, bid_sz, ask_sz, last, volume}`
- Parquet partitioning by date + symbol for fast columnar reads
- Synthetic LOB data using Hawkes process (for strategy testing without market data costs)

---

## Key Technologies

| Domain | Tools |
|---|---|
| Core language | Python 3.11, NumPy, Pandas |
| ML / DL | LightGBM, XGBoost, PyTorch, scikit-learn |
| Time-series | statsmodels, arch, hmmlearn |
| RL | Gymnasium, stable-baselines3 |
| Data infra | Parquet, HDF5 (h5py), Redis, websockets |
| Backtesting | Custom event-driven engine + Vectorbt for prototyping |
| Visualization | Plotly, Matplotlib, Seaborn |
| Testing | pytest, pytest-asyncio |
| CI/CD | GitHub Actions |
| Profiling | line_profiler, memory_profiler, py-spy |

---

## Quickstart

```bash
# Clone the repo
git clone https://github.com/yourusername/hft-ai-lab.git
cd hft-ai-lab

# Set up environment
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Run market microstructure analysis
python 01_market_microstructure/order_book_reconstruction.py

# Run backtesting engine on pairs trading strategy
python 04_backtesting/backtest_runner.py --config configs/strategy_config.yaml

# Stream live tick data (requires API key)
python 08_data_infrastructure/websocket_feed.py --symbol AAPL --source alpaca

# Run tests
pytest tests/ -v
```

---

## Background & Motivation

I spent several years at **Ford Motor Company** as a data scientist in warranty analytics — building survival models, anomaly detection pipelines, and large-scale predictive systems for vehicle warranty claim forecasting. That work sharpened my skills in:

- Statistical modeling under noise and missing data
- Feature engineering from complex time-series (warranty event logs ≈ trade logs)
- Production ML pipeline design
- Stakeholder communication of probabilistic outputs

HFT is the most demanding application of these same skills — just at microsecond granularity, with immediate financial feedback. This repo is my systematic study of that translation.

---

## Roadmap

- [ ] Add options microstructure module (put-call parity deviations, vol surface)
- [ ] Add crypto perpetual funding rate arbitrage signal
- [ ] Replace Python execution loop with Rust FFI for latency-critical path
- [ ] Add live paper-trading integration via Alpaca API
- [ ] Add GPU-accelerated LOB feature computation (cuDF/RAPIDS)

---

## References & Reading

- Avellaneda & Stoikov (2008) — *High-frequency trading in a limit order book*
- Cartea, Jaimungal & Penalva (2015) — *Algorithmic and High-Frequency Trading*
- Gould et al. (2013) — *Limit order books*
- Harris (2003) — *Trading and Exchanges: Market Microstructure for Practitioners*
- Lopez de Prado (2018) — *Advances in Financial Machine Learning*
- Cont, Kukanov & Stoikov (2014) — *The price impact of order book events*

---

## License

MIT — see [LICENSE](LICENSE) for details.

---

*Built with curiosity, rigor, and a lot of tick data.*
