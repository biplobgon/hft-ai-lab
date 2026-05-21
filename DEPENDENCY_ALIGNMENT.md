# Dependency Alignment Summary - setup.py vs requirements.txt

## Overview

Fixed the dependency discrepancy between `setup.py` and `requirements.txt` by:

1. **Adding missing dependencies to setup.py**: ts-kalman, protobuf, msgpack, python-dotenv, requests, pytest-benchmark
2. **Creating a modular requirements file structure** for flexible installation options
3. **Aligning all three files** so they reference the same versions

---

## New Requirements File Structure

### `requirements-base.txt`
**Runtime dependencies only** — use this for production deployments.
- Core scientific computing: numpy, pandas, scipy, scikit-learn, torch
- ML frameworks: lightgbm, xgboost, statsmodels
- Time-series: arch, hmmlearn, ts-kalman
- Infrastructure: pyarrow, h5py, redis, websockets, protobuf, msgpack
- Utilities: click, pyyaml, python-dotenv, requests
- Visualization: plotly, matplotlib, seaborn
- RL: gymnasium, stable-baselines3

```bash
pip install -r requirements-base.txt
```

### `requirements-dev.txt`
**Development & testing** — includes base + dev tools.
- Includes everything from `requirements-base.txt`
- Testing: pytest, pytest-asyncio, pytest-cov, pytest-benchmark
- Code quality: black, flake8, mypy, pylint
- Profiling: line-profiler, memory-profiler, py-spy

```bash
pip install -r requirements-dev.txt
```

### `requirements-optional.txt`
**Optional data providers** — install only what you need.
- alpaca-trade-api (for Alpaca data)
- polygon-api-client (for Polygon.io data)
- ccxt (for crypto exchanges)

```bash
pip install -r requirements-optional.txt
```

### `requirements.txt`
**Unified file** — backward compatible, includes everything.
- All base + dev + optional dependencies
- Use for quick `pip install -r requirements.txt`

---

## Mapping: setup.py ↔ requirements files

| setup.py Section | Target File |
|---|---|
| `install_requires` | `requirements-base.txt` |
| `extras_require["dev"]` | `requirements-dev.txt` |
| `extras_require["profile"]` | `requirements-dev.txt` |
| `extras_require["data"]` | `requirements-optional.txt` |
| `requirements.txt` | All combined |

---

## Updated Makefile Targets

| Command | Install Source | Use Case |
|---|---|---|
| `make install-base` | `requirements-base.txt` | Production runtime only |
| `make install-dev` | `requirements-dev.txt` + extras | Development & testing |
| `make install` | All extras from setup.py | Default: dev + profile + data |
| `make install-all` | `requirements.txt` + setup.py extras | Maximum compatibility |

---

## Dependencies Added to setup.py

The following were missing from `setup.py` but present in `requirements.txt`:

✅ `ts-kalman>=0.2.0` — Added to install_requires
✅ `protobuf>=4.24.0` — Added to install_requires
✅ `msgpack>=1.0.0` — Added to install_requires
✅ `python-dotenv>=1.0.0` — Added to install_requires
✅ `requests>=2.31.0` — Added to install_requires
✅ `pytest-benchmark>=4.0.0` — Added to extras_require["dev"]

---

## Verification

- ✅ All dependencies in `requirements.txt` are now in `setup.py`
- ✅ `setup.py` can be imported and parsed without errors
- ✅ Modular structure allows flexible installation
- ✅ Single source of truth for version constraints
- ✅ Backward compatible (original `pip install -r requirements.txt` still works)

---

## Installation Examples

```bash
# Production: minimal dependencies
pip install -r requirements-base.txt

# Development: includes testing tools
pip install -r requirements-dev.txt

# Production with data providers
pip install -r requirements-base.txt -r requirements-optional.txt

# Full installation (backward compatible)
pip install -r requirements.txt

# Also works with setup.py extras
pip install -e ".[dev,profile,data]"
```

---

## Notes

- All pinned minimum versions match across `setup.py` and requirement files
- Use `-r` syntax in `requirements-dev.txt` to include `requirements-base.txt` (reduces duplication)
- `requirements-optional.txt` is independent (data providers only)
- The main `requirements.txt` remains for backward compatibility and full installations
