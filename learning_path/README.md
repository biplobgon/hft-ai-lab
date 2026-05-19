# 📚 Learning Path: High-Frequency Trading from Scratch

Welcome! This directory provides a **complete sequential guide** to learning HFT, from foundational concepts to production implementation.

## Why This Learning Path?

HFT combines multiple disciplines: finance, mathematics, computer science, and statistics. Learning in isolation (e.g., just market microstructure without coding skills) makes it hard to appreciate real problems. This path teaches **integrated concepts** that directly apply to the modules in this repository.

---

## Structure Overview

| Week(s) | Module | Focus | Time | Difficulty |
|---------|--------|-------|------|-----------|
| **0** | Prerequisites | Math, Python, trading basics | 1–2 hrs | ⭐ |
| **1** | Financial Fundamentals | Markets, instruments, trading | 2–3 hrs | ⭐ |
| **2** | Market Microstructure 101 | Order books, spreads, impact | 3–4 hrs | ⭐⭐ |
| **3** | Statistical Concepts | Time-series, volatility, correlation | 3–4 hrs | ⭐⭐ |
| **4** | Trading Strategies | Signal ideas, strategy types | 3–4 hrs | ⭐⭐ |
| **5** | Algorithm Design | System architecture, latency | 4–5 hrs | ⭐⭐⭐ |
| **6–7** | Implementation | Code structure, feature engineering | 8–10 hrs | ⭐⭐⭐ |
| **8–9** | Backtesting & Validation | Event-driven testing, metrics | 8–10 hrs | ⭐⭐⭐ |
| **10** | Deployment & Monitoring | Live trading, risk controls | 3–4 hrs | ⭐⭐⭐⭐ |

**Total: ~40–50 hours of focused learning**

---

## How to Use This Path

### Option 1: Structured Sequential (Recommended)
1. Read **00_prerequisites.md** (verify you have basics)
2. Follow each module in order
3. Do practice exercises (links in each module)
4. Refer to reference files as needed

### Option 2: Targeted Learning
- Jump to module relevant to your interest
- Use reference glossary for unfamiliar terms
- Refer back to prerequisites if concepts don't click

### Option 3: Integrate with Repository
- Learn **01_financial_fundamentals.md** → explore `01_market_microstructure/`
- Learn **02_market_microstructure_basics.md** → study `02_feature_engineering/`
- Learn **03_statistical_concepts.md** → understand `05_ml_models/`
- Learn **04_trading_strategies.md** → explore `03_alpha_research/`
- Learn **06_algorithm_design.md** → understand `04_backtesting/` and `07_execution/`

---

## File Guide

| File | Purpose | Read When |
|------|---------|-----------|
| **00_prerequisites.md** | Check foundational skills | Starting out |
| **01_financial_fundamentals.md** | Learn financial markets | Beginner |
| **02_market_microstructure_basics.md** | Understand order books | Week 2 |
| **03_statistical_concepts.md** | Learn time-series stats | Week 3 |
| **04_trading_strategies.md** | Strategy ideas & types | Week 4 |
| **05_algorithm_design.md** | System architecture | Week 5 |
| **06_implementation.md** | Practical coding | Weeks 6–7 |
| **07_backtesting.md** | Testing strategies | Weeks 8–9 |
| **08_deployment.md** | Live trading | Week 10 |
| **reference_glossary.md** | Key terms & definitions | Anytime (lookup) |
| **recommended_readings.md** | Books, papers, resources | Throughout |

---

## Learning Philosophy

### 1. **Progressive Complexity**
Each module builds on previous ones. Don't skip fundamentals.

### 2. **Theory + Practice**
Concepts paired with:
- Worked examples
- Python code snippets
- Links to repo modules
- Practice exercises

### 3. **Production Focus**
Learn how **real systems** work, not just theory:
- Latency matters
- Transaction costs bite
- Data quality is critical
- Risk management is non-negotiable

### 4. **Intuition Building**
Emphasizes *why* things work, not just *how*:
- Why bid-ask spread varies
- Why market impact is nonlinear
- Why walk-forward validation prevents overfitting

---

## Quick Reference

### Most Important Concepts
1. **Order book dynamics** — Foundation for all HFT
2. **Queue imbalance** — Best predictor of short-term direction
3. **Transaction costs** — Why most strategies fail
4. **Look-ahead bias** — Most common backtesting error
5. **Walk-forward validation** — Proper way to test strategies

### Common Beginner Mistakes
❌ Believing backtest Sharpe ratios (add 30–50% slippage in reality)
❌ Ignoring bid-ask spread in strategy development
❌ Using close prices as fill prices (actual fills worse)
❌ Testing only in bull markets (survivorship bias)
❌ Thinking faster = better (reliability > speed)

### Key Mindset Shifts
- From: "*What if I had perfect data?*" → To: "*What works with realistic data?*"
- From: "*I found a pattern*" → To: "*Is this pattern robust out-of-sample?*"
- From: "*Speed at all costs*" → To: "*Speed within reliability constraints*"
- From: "*High Sharpe ratio*" → To: "*Can I scale this without market impact?*"

---

## Prerequisites Check

Before starting, verify you have:

| Topic | Needed? | If Not, See |
|-------|---------|------------|
| Python (intermediate) | ✅ | 00_prerequisites.md |
| NumPy/Pandas basics | ✅ | 00_prerequisites.md |
| Finance (stock markets 101) | ✅ | 01_financial_fundamentals.md |
| Statistics (mean, std, correlation) | ✅ | 03_statistical_concepts.md |
| Linear algebra basics | ⚠️ | Optional (nice-to-have) |
| Calculus basics | ⚠️ | Optional (for advanced topics) |

---

## Tips for Success

### 1. **Code Along**
Don't just read examples. Type them out, experiment, break things.

```python
# Example from learning path
imbalance = (bid_size - ask_size) / (bid_size + ask_size)
# Try different values, visualize behavior
```

### 2. **Build Mental Models**
Draw diagrams, explain concepts aloud, teach someone else.

### 3. **Connect Theory to Practice**
After each learning module, explore corresponding repo module:
```
Learn: Queue imbalance predicts direction
See: 02_feature_engineering/orderbook_features.py
Code: Build queue imbalance feature yourself
Test: Backtest on real data
```

### 4. **Ask Questions**
When confused:
1. Check reference_glossary.md
2. Reread the concept explanation
3. Search for external examples
4. Ask ChatGPT or LLM with context
5. Post GitHub Issue with concrete question

### 5. **Track Progress**
After each module, write one sentence:
- What surprised you?
- What's your key takeaway?
- What would you implement first?

---

## Estimated Timeline

- **Motivated learner (4–5 hrs/week):** 10–12 weeks
- **Part-time (2–3 hrs/week):** 16–20 weeks
- **Intensive sprint (full-time):** 1–2 weeks (not recommended; needs integration time)

**Sweet spot:** 1 module per week (3–4 hours) allows time to:
- Digest concepts
- Code examples
- Relate to real systems
- Let ideas settle

---

## After You Finish

Once you complete all 10 modules:

1. **Pick one strategy** (pairs trading, momentum, mean-reversion)
2. **Implement end-to-end** using this repo:
   - Feature engineering (02)
   - Signal generation (03)
   - Backtesting (04)
   - Risk management (06)
   - Execution (07)
3. **Write a tearsheet** documenting:
   - Backtest results (Sharpe, Calmar, max DD)
   - Out-of-sample validation
   - Lessons learned
   - What you'd do differently
4. **Contribute back** to repo with your implementation

---

## Resource Overview

### 📖 Classic Books
- **Harris (2003):** "Trading and Exchanges" (market microstructure)
- **Cartea et al. (2015):** "Algorithmic and High-Frequency Trading"
- **Lopez de Prado (2018):** "Advances in Financial Machine Learning"

### 📊 Academic Papers
- See **recommended_readings.md** for complete list
- Key topics: Kyle's model, market impact, microstructure

### 💻 Code Resources
- All code examples in learning path
- Corresponding repo modules for real implementations
- Practice exercises with solutions

### 🎓 Online Communities
- QuantConnect (backtesting platform)
- Kaggle Competitions (financial competitions)
- r/algotrading (Reddit community)

---

## Troubleshooting

**"I'm lost, concepts aren't clicking"**
→ Go back 1–2 modules, re-read with fresh eyes. Often a prerequisite wasn't fully internalized.

**"I understand the concept but can't code it"**
→ Separate concerns: (1) Understand algorithm, (2) Implement in Python. Do one at a time.

**"My backtest looks too good to be true"**
→ It probably is! Check for look-ahead bias first. See module 07_backtesting.md for validation checklist.

**"I want to skip to X module"**
→ Go ahead, but mark gaps. If confused later, backfill from prerequisites.

---

## Contact & Questions

- 📖 Check reference_glossary.md for term definitions
- 🔍 Search recommended_readings.md for deeper dives
- 🐛 GitHub Issues for specific technical questions
- 💬 GitHub Discussions for broader HFT questions

---

**Ready to start?** Begin with [00_prerequisites.md](00_prerequisites.md)

*Note: This learning path is designed to prepare you for the modules in this repository. Reading + implementing = real mastery.*

⚡ **Happy learning!**
