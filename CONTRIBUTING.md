# Contributing to hft-ai-lab

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

## Code of Conduct

- Be respectful and professional
- Welcome diverse perspectives
- Focus on code quality and rigor

## Development Workflow

### 1. Setup Development Environment

```bash
# Clone the repo
git clone https://github.com/yourusername/hft-ai-lab.git
cd hft-ai-lab

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in dev mode
pip install -e ".[dev]"

# Install pre-commit hooks
pip install pre-commit
pre-commit install
```

### 2. Create a Feature Branch

```bash
# Create branch from develop
git checkout develop
git pull origin develop
git checkout -b feature/your-feature-name

# Use descriptive branch names:
# - feature/new-signal-type
# - fix/backtest-lookahead-bias
# - docs/add-lstm-examples
```

### 3. Code Standards

#### Style
```bash
# Format with black
black . --line-length=100

# Check linting
flake8 .
pylint hft_ai_lab/

# Type checking
mypy . --ignore-missing-imports
```

#### Testing
```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=hft_ai_lab --cov-report=html

# Coverage must be > 80% for core modules
```

#### Documentation
```python
def my_function(data: np.ndarray, threshold: float = 0.5) -> Tuple[int, float]:
    """Short one-liner description.
    
    Longer description of what this function does, including
    the algorithm or approach used.
    
    Args:
        data: Input array of shape (n_samples, n_features)
        threshold: Classification threshold, must be in [0, 1]
    
    Returns:
        Tuple of (class_label, confidence_score)
    
    Raises:
        ValueError: If threshold not in [0, 1]
    
    Example:
        >>> label, conf = my_function(np.array([[1, 2, 3]]), 0.5)
        >>> label
        1
    """
```

### 4. Commit Messages

```
# Format: <type>(<scope>): <subject>

Types: feat, fix, docs, style, refactor, test, perf
Scope: module (e.g., 03_alpha_research, 04_backtesting)
Subject: Imperative, lowercase, no period, < 50 chars

Examples:
feat(03_alpha_research): add LSTM signal generator
fix(04_backtesting): resolve look-ahead bias in feature computation
docs(README): update quickstart with data download instructions
perf(08_data_infrastructure): optimize Parquet read performance
```

### 5. Pull Request Checklist

- [ ] Branch is up-to-date with develop
- [ ] Tests pass: `pytest tests/ -v`
- [ ] Coverage maintained: `pytest --cov=hft_ai_lab`
- [ ] Code formatted: `black . --line-length=100`
- [ ] Linting passes: `flake8 .`
- [ ] Type hints complete: `mypy .`
- [ ] Docstrings added
- [ ] CHANGELOG.md updated
- [ ] No secrets in commits

### 6. PR Description Template

```markdown
## Description
Brief description of changes.

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Performance improvement
- [ ] Documentation

## Motivation & Context
Why are these changes needed?

## Testing
How did you test this? Include commands and sample data if applicable.

## Performance Impact
Any latency or memory changes? Provide benchmarks.

## Reviewer Notes
Any gotchas or things reviewers should pay attention to?
```

## Module-Specific Guidelines

### 01 — Market Microstructure
- Validate tick order (ts_ns must be monotonic)
- Include explicit bid < ask checks
- Document spread calculations thoroughly

### 02 — Feature Engineering
- All features should return normalized values (0–1 or z-scored)
- Avoid look-ahead bias (features computed only from past data)
- Test numerical stability with extreme market moves

### 03 — Alpha Research
- Validate signals on walk-forward out-of-sample data
- Report Sharpe ratio, Calmar, max drawdown, hit rate
- Document signal alpha decay over time

### 04 — Backtesting
- No look-ahead bias by design (critical!)
- Include realistic transaction costs
- Compare backtest performance to paper trading results

### 05 — ML Models
- Include model versioning and checkpointing
- Monitor prediction confidence distribution
- Implement retraining schedules and drift detection

### 06 — Risk Management
- Test edge cases (market gaps, circuit breakers)
- Validate VaR calculations vs. historical outcomes
- Document all position sizing assumptions

### 07 — Execution
- Measure and report latency percentiles (p50, p95, p99)
- Test order state transitions exhaustively
- Validate market impact calculations

### 08 — Data Infrastructure
- Ensure backpressure handling (no memory blowup)
- Validate data quality metrics (staleness, spreads)
- Include synthetic data generation for testing

## Performance Expectations

### Latency Budgets
- Microstructure feature computation: < 50 μs
- Signal generation: < 100 μs
- Order submission: < 500 μs
- Data storage (Parquet write): < 1 ms per record

### Throughput
- Tick processing: 1M+ ticks/second
- Feature computation: 10K features/second
- Backtest replay: 10M+ ticks/second

## Questions?

- Check [.instructions.md](.instructions.md) for project overview
- Review module SKILL.md files for domain-specific guidance
- Open an issue with `[question]` tag
- Discussion: GitHub Discussions or Slack

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

*Built with rigor. Reviewed with skepticism. Deployed with caution.*
