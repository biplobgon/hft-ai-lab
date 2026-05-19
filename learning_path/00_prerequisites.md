# 00 — Prerequisites: Check Your Foundations

Before starting HFT learning, verify you have these foundational skills. This module should take **1–2 hours**.

---

## Part 1: Python & Programming

### Required: Intermediate Python
You should be comfortable with:
- ✅ Variables, data types, control flow
- ✅ Functions, modules, imports
- ✅ Object-oriented programming (classes, inheritance)
- ✅ File I/O, error handling (try/except)
- ✅ List/dict comprehensions
- ✅ Working with timestamps

### Quick Test
Can you write this without looking it up?

```python
# Should understand this code instantly
import time
from dataclasses import dataclass
from typing import List

@dataclass
class Trade:
    symbol: str
    price: float
    qty: float
    ts_ns: int = None
    
    def __post_init__(self):
        if self.ts_ns is None:
            self.ts_ns = time.time_ns()

def filter_trades(trades: List[Trade], min_price: float) -> List[Trade]:
    return [t for t in trades if t.price > min_price]

# Usage
trades = [Trade('AAPL', 150.5, 100), Trade('MSFT', 300.0, 50)]
expensive = filter_trades(trades, 200)
```

**If yes:** Move to NumPy/Pandas  
**If no:** Recommend: Codecademy Python course or Real Python tutorials

---

## Part 2: NumPy & Pandas

### Required: Working Knowledge
You should be comfortable with:

```python
import numpy as np
import pandas as pd

# NumPy: Arrays and vectorized operations
prices = np.array([100, 101, 99, 102, 100])
returns = np.diff(prices) / prices[:-1]  # Vectorized
print(f"Mean return: {np.mean(returns):.4f}")
print(f"Volatility: {np.std(returns):.4f}")

# Pandas: Time-series data
df = pd.DataFrame({
    'ts': pd.date_range('2023-01-01', periods=5),
    'price': prices,
    'volume': np.random.randint(1000, 5000, 5)
})
df.set_index('ts', inplace=True)
df['returns'] = df['price'].pct_change()
print(df)
```

### Quick Test
Can you:
1. Create a NumPy array from a list? ✅
2. Compute mean, std, percentiles? ✅
3. Index/slice DataFrames? ✅
4. Apply functions with `apply()` or `map()`? ✅
5. Resample time-series data? ✅
6. Merge/join DataFrames? ✅

**If yes to most:** Good to go  
**If no:** Recommend: "Python for Data Analysis" (Wes McKinney) ch. 4–6

---

## Part 3: Basic Statistics

### Required: Concepts You Should Know

```python
import numpy as np
from scipy import stats

# Mean: center of distribution
data = np.array([100, 102, 98, 105, 101])
mean = np.mean(data)
print(f"Mean: {mean:.2f}")

# Standard deviation: spread around mean
std = np.std(data)
print(f"Std: {std:.2f}")

# Z-score: how many stds away from mean
z_scores = (data - mean) / std
print(f"Z-scores: {z_scores}")

# Correlation: relationship between two variables
returns1 = np.array([0.01, -0.005, 0.02, -0.01, 0.015])
returns2 = np.array([0.005, -0.008, 0.025, -0.012, 0.018])
correlation = np.corrcoef(returns1, returns2)[0, 1]
print(f"Correlation: {correlation:.3f}")

# Normal distribution
p_value = stats.norm.cdf(2.0)  # Cumulative prob
print(f"P(Z<2): {p_value:.4f}")
```

### Quick Test
Do you understand:
1. Mean, median, mode? ✅
2. Standard deviation? ✅
3. Normal distribution (bell curve)? ✅
4. Percentiles? ✅
5. Correlation vs. causation? ✅
6. P-values? (⚠️ Advanced, okay if not yet)

**If yes to 1–5:** Good to go  
**If no:** Recommend: Khan Academy Statistics course (free, 10 hours)

---

## Part 4: Basic Finance Knowledge

### Required: Understand These Terms

| Term | Definition | Example |
|------|-----------|---------|
| **Stock** | Ownership share in a company | 100 shares of AAPL |
| **Price** | Market value of a stock | $150 per share |
| **Bid/Ask** | Buy/sell prices; spread is the difference | Bid $150, Ask $150.01 |
| **Volume** | How many shares traded in a period | 1 million shares/day |
| **Return** | % change in price | 2% daily return |
| **Volatility** | Std dev of returns; measure of risk | 15% annual volatility |
| **Market cap** | Stock price × shares outstanding | $3 trillion for Apple |
| **Liquidity** | How easily you can buy/sell | High for AAPL, low for penny stocks |

### Quick Test
Can you explain:
1. Why bid < ask? ✅
2. What a "liquid" stock means? ✅
3. How to calculate daily return? ✅
4. Why volatility matters? ✅
5. The difference between price and return? ✅

**If yes:** Move to module 01  
**If no:** 
- Watch "Stock Market Basics" videos (YouTube, 30 min)
- Read [01_financial_fundamentals.md](01_financial_fundamentals.md) before moving to module 02

---

## Part 5: Development Environment Setup

### Required Tools
You need:
- ✅ Python 3.11+
- ✅ Virtual environment (venv)
- ✅ pip or conda for packages
- ✅ Text editor or IDE (VS Code, PyCharm)
- ✅ Git for version control

### Quick Verification
```bash
# Check Python version
python --version  # Should be 3.11+

# Check key packages installed
python -c "import numpy, pandas, scipy; print('All good!')"

# Check git
git --version

# Check you can run pytest
pip install pytest
pytest --version
```

### Setup This Repository
```bash
# Clone the repo
git clone https://github.com/yourusername/hft-ai-lab.git
cd hft-ai-lab

# Create virtual environment
python -m venv venv
source venv/bin/activate  # macOS/Linux
# or: venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Verify
pytest tests/test_sample.py -v
```

---

## Part 6: Mindset & Approach

### Key Mindsets for HFT Learning

1. **Precision matters**
   - "Approximately" price → 100 errors in 10K ticks
   - Always use precise timestamps, careful calculations

2. **Backtest results lie**
   - A 3.0 Sharpe backtest → ~1.5 in reality
   - Always account for slippage, fees, realistic costs

3. **Speed is overrated (until it's not)**
   - 100 μs faster order doesn't matter if fill rate drops
   - Build correct, then optimize

4. **Data quality > quantity**
   - 1 year of clean data > 10 years with gaps/errors
   - Check data carefully before building on it

5. **Simple beats complex (usually)**
   - Queue imbalance > 10 features from fancy ML
   - Add complexity only when needed

---

## Part 7: Self-Assessment Checklist

Before proceeding, check off:

- [ ] I can write Python functions with type hints
- [ ] I'm comfortable with NumPy arrays (create, index, operations)
- [ ] I can load/manipulate data with Pandas DataFrames
- [ ] I understand mean, std dev, correlation
- [ ] I know what bid/ask/spread mean
- [ ] I understand stock returns calculation
- [ ] I have Python 3.11+ installed with required packages
- [ ] I can clone and run tests on this repository
- [ ] I'm ready to spend ~1 hour per week on learning

**Checked all 9?** Ready for [01_financial_fundamentals.md](01_financial_fundamentals.md)

**Checked 7–8?** Fine, proceed but mark gaps

**Checked < 7?** Spend 1–2 hours on prerequisites first

---

## Resources

### Python
- **Real Python:** https://realpython.com (free tutorials)
- **Python Docs:** https://docs.python.org/3/ (reference)
- **NumPy Guide:** https://numpy.org/doc/stable/user/basics.html

### Statistics
- **Khan Academy:** https://www.khanacademy.org/math/statistics (free)
- **StatQuest (YouTube):** Josh Starmer's channel (free, excellent)

### Finance Basics
- **Investopedia:** https://www.investopedia.com (definitions)
- **Khan Academy — Finance:** https://www.khanacademy.org/economics-finance-domain

---

## Next Steps

✅ If prerequisites are solid: **Start [01_financial_fundamentals.md](01_financial_fundamentals.md)**

⚠️ If shaky on Python: Do one online Python course (2–3 hours)

⚠️ If shaky on stats: Watch Khan Academy statistics (3–5 hours)

⚠️ If shaky on finance: Skim Investopedia articles on bid/ask, stocks, returns

---

*You don't need to be an expert in any of these — just comfortable. You'll deepen knowledge as you apply it.*

**Ready?** → [01_financial_fundamentals.md](01_financial_fundamentals.md)
