---
name: Risk Management & Position Control
description: SKILL — Real-time risk monitoring, position sizing, VaR calculation, drawdown control
module: 06_risk_management
---

# ⚠️ SKILL — Risk Management & Position Control

## Overview
Risk management separates **winning traders from broke traders**. This module implements:
- **Position sizing** (Kelly criterion, volatility targeting)
- **Real-time risk monitoring** (hard stops, drawdown breakers)
- **VaR & expected shortfall** (tail risk quantification)
- **Portfolio-level risk** (correlation-adjusted exposure)

---

## Position Sizing

### Kelly Criterion
**Formula:** f* = (bp - q) / b  
where:
- f* = fraction of capital to wager
- p = win probability (hit rate)
- q = 1 - p = loss probability
- b = payoff ratio (avg_win / avg_loss)

```python
class PositionSizer:
    def __init__(self, capital: float, risk_per_trade: float = 0.02):
        self.capital = capital
        self.risk_per_trade = risk_per_trade  # Max 2% risk per trade
    
    def kelly_size(self, hit_rate: float, payoff_ratio: float) -> float:
        """Calculate position size using Kelly criterion."""
        p = hit_rate
        q = 1 - hit_rate
        b = payoff_ratio
        
        f_star = (b * p - q) / b
        
        # Sanity checks
        if f_star <= 0:
            return 0.0
        if f_star > 0.25:
            # Use fractional Kelly for safety
            f_star = f_star * 0.25  # 25% of full Kelly
        
        # Convert to notional position
        position_notional = self.capital * f_star
        return position_notional
    
    def volatility_targeting_size(self, signal_confidence: float,
                                  volatility: float,
                                  target_vol: float = 0.15) -> float:
        """Size based on volatility targeting."""
        # Adjust notional by vol
        vol_adjustment = target_vol / (volatility + 1e-9)
        position_notional = self.capital * signal_confidence * vol_adjustment
        
        # Cap at max risk
        max_position = self.capital * self.risk_per_trade
        return min(position_notional, max_position)
```

### Constraints
```python
class PositionConstraints:
    def __init__(self):
        self.max_single_position = 0.1  # 10% of capital
        self.max_sector_exposure = 0.3  # 30% in one sector
        self.max_leverage = 3.0          # 3x leverage max
    
    def check_constraints(self, proposed_position: float,
                         total_notional: float,
                         sector_exposure: float) -> bool:
        """Validate position meets risk limits."""
        if proposed_position > total_notional * self.max_single_position:
            return False
        if sector_exposure > self.max_sector_exposure:
            return False
        if total_notional > self.max_leverage:
            return False
        return True
```

---

## Real-Time Risk Monitoring

```python
class RiskMonitor:
    def __init__(self, portfolio: Portfolio, capital: float):
        self.portfolio = portfolio
        self.initial_capital = capital
        
        # Risk limits
        self.max_daily_loss = capital * 0.05  # 5% stop-loss
        self.max_drawdown = capital * 0.20    # 20% max drawdown
        self.max_hourly_loss = capital * 0.01  # 1% per hour
    
    def check_risk_limits(self) -> Dict[str, bool]:
        """Real-time risk check."""
        current_equity = self.portfolio.get_total_equity()
        daily_pnl = current_equity - self.initial_capital
        
        limits_ok = {
            'daily_loss_ok': daily_pnl > -self.max_daily_loss,
            'drawdown_ok': self._get_current_drawdown() < self.max_drawdown,
            'hourly_loss_ok': self._get_hourly_pnl() > -self.max_hourly_loss,
        }
        
        return limits_ok
    
    def _get_current_drawdown(self) -> float:
        """Peak-to-trough from highest equity."""
        if not self.portfolio.equity_curve:
            return 0.0
        
        peak = max(self.portfolio.equity_curve)
        current = self.portfolio.equity_curve[-1]
        return (peak - current) / peak if peak > 0 else 0.0
    
    def _get_hourly_pnl(self) -> float:
        """P&L in last hour (mock implementation)."""
        # Would track timestamps and compute
        return 0.0
    
    def should_halt_trading(self) -> bool:
        """Hard stop: halt all trading if risk limits breached."""
        limits = self.check_risk_limits()
        return not all(limits.values())
```

---

## VaR Calculation

### Parametric VaR (Normal Distribution Assumption)
```python
import scipy.stats as stats

class ParametricVaR:
    def __init__(self, confidence_level: float = 0.95):
        self.confidence = confidence_level
        self.z_score = stats.norm.ppf(confidence_level)
    
    def calculate_var(self, mean_return: float, volatility: float,
                      position_size: float) -> float:
        """Parametric VaR (assumes normal distribution)."""
        # VaR = position_size * (mean - z * vol)
        var = position_size * (mean_return - self.z_score * volatility)
        return var
```

### Historical VaR (Non-parametric)
```python
class HistoricalVaR:
    def __init__(self, lookback: int = 252):
        self.lookback = lookback
        self.returns_history = []
    
    def add_return(self, r: float):
        self.returns_history.append(r)
        if len(self.returns_history) > self.lookback:
            self.returns_history.pop(0)
    
    def calculate_var(self, confidence_level: float = 0.95,
                      position_size: float = 1.0) -> float:
        """VaR from historical percentile."""
        if len(self.returns_history) < 30:
            return 0.0
        
        returns_sorted = np.sort(self.returns_history)
        percentile_idx = int(len(returns_sorted) * (1 - confidence_level))
        worst_return = returns_sorted[percentile_idx]
        
        var = position_size * abs(worst_return)
        return var
```

### Expected Shortfall (CVaR)
```python
def expected_shortfall(returns: np.ndarray, 
                       confidence_level: float = 0.95) -> float:
    """Expected loss beyond VaR."""
    sorted_returns = np.sort(returns)
    percentile_idx = int(len(sorted_returns) * (1 - confidence_level))
    
    # Mean of returns worse than VaR
    tail_returns = sorted_returns[:percentile_idx]
    cvar = np.mean(np.abs(tail_returns))
    return cvar
```

---

## Portfolio-Level Risk

### Correlation-Adjusted Risk
```python
class PortfolioRisk:
    def __init__(self, symbols: List[str]):
        self.symbols = symbols
        self.correlation_matrix = None
        self.volatilities = {}
    
    def estimate_portfolio_vol(self, position_sizes: Dict[str, float],
                               returns_data: pd.DataFrame) -> float:
        """Portfolio vol accounting for correlations."""
        # Covariance matrix
        cov_matrix = returns_data.cov()
        
        # Weights
        weights = np.array([position_sizes.get(s, 0) for s in self.symbols])
        weights = weights / np.sum(np.abs(weights)) if np.sum(np.abs(weights)) > 0 else weights
        
        # Portfolio variance
        portfolio_variance = weights @ cov_matrix.values @ weights.T
        portfolio_vol = np.sqrt(portfolio_variance)
        
        return portfolio_vol
```

---

## Greeks for Options Strategies

```python
from scipy.stats import norm

class GreeksCalculator:
    @staticmethod
    def d1(S: float, K: float, T: float, r: float, sigma: float) -> float:
        """Black-Scholes d1."""
        return (np.log(S / K) + (r + 0.5 * sigma ** 2) * T) / (sigma * np.sqrt(T))
    
    @staticmethod
    def d2(S: float, K: float, T: float, r: float, sigma: float) -> float:
        """Black-Scholes d2."""
        d1 = GreeksCalculator.d1(S, K, T, r, sigma)
        return d1 - sigma * np.sqrt(T)
    
    @staticmethod
    def delta(S: float, K: float, T: float, r: float, 
              sigma: float, option_type: str = 'call') -> float:
        """Option delta (price sensitivity to underlying)."""
        d1 = GreeksCalculator.d1(S, K, T, r, sigma)
        if option_type == 'call':
            return norm.cdf(d1)
        else:
            return norm.cdf(d1) - 1
    
    @staticmethod
    def gamma(S: float, K: float, T: float, r: float, sigma: float) -> float:
        """Convexity sensitivity."""
        d1 = GreeksCalculator.d1(S, K, T, r, sigma)
        return norm.pdf(d1) / (S * sigma * np.sqrt(T))
    
    @staticmethod
    def vega(S: float, K: float, T: float, r: float, sigma: float) -> float:
        """Sensitivity to volatility changes (per 1% vol change)."""
        d1 = GreeksCalculator.d1(S, K, T, r, sigma)
        return S * norm.pdf(d1) * np.sqrt(T) / 100
    
    @staticmethod
    def theta(S: float, K: float, T: float, r: float,
              sigma: float, option_type: str = 'call') -> float:
        """Time decay (per day)."""
        d1 = GreeksCalculator.d1(S, K, T, r, sigma)
        d2 = GreeksCalculator.d2(S, K, T, r, sigma)
        
        if option_type == 'call':
            theta = (-S * norm.pdf(d1) * sigma / (2 * np.sqrt(T)) -
                     r * K * np.exp(-r * T) * norm.cdf(d2))
        else:
            theta = (-S * norm.pdf(d1) * sigma / (2 * np.sqrt(T)) +
                     r * K * np.exp(-r * T) * norm.cdf(-d2))
        
        return theta / 365  # Per day
```

---

## Risk Dashboard (Real-Time Display)

```python
import pandas as pd

class RiskDashboard:
    def __init__(self, portfolio: Portfolio, monitor: RiskMonitor):
        self.portfolio = portfolio
        self.monitor = monitor
    
    def get_summary(self) -> str:
        """Print risk summary."""
        equity = self.portfolio.get_total_equity()
        daily_pnl = equity - self.portfolio.capital
        
        summary = f"""
        === RISK DASHBOARD ===
        Equity:             ${equity:,.0f}
        Daily P&L:          ${daily_pnl:,.0f} ({daily_pnl / self.portfolio.capital * 100:.2f}%)
        Max Drawdown:       {self.monitor._get_current_drawdown() * 100:.2f}%
        Unrealized P&L:     ${self.portfolio.unrealized_pnl:,.0f}
        Realized P&L:       ${self.portfolio.realized_pnl:,.0f}
        
        Positions:          {len(self.portfolio.positions)}
        Trades:             {len(self.portfolio.trade_history)}
        
        Risk Limits:
        - Daily loss OK:    {self.monitor.check_risk_limits()['daily_loss_ok']}
        - Drawdown OK:      {self.monitor.check_risk_limits()['drawdown_ok']}
        - Hourly loss OK:   {self.monitor.check_risk_limits()['hourly_loss_ok']}
        """
        return summary
```

---

## Common Risk Pitfalls

❌ **No position sizing** → Blow up account on first loss  
✅ Size by Kelly criterion or volatility targeting

❌ **Ignoring correlation** → Think diversified, actually concentrated  
✅ Monitor portfolio-level correlations

❌ **Trusting parametric VaR** → Tails fatter than Normal distribution  
✅ Use historical VaR or Expected Shortfall

❌ **No hard stops** → Hope you'll recover (you won't)  
✅ Automatic halt on 5% daily loss

❌ **Monitoring only P&L** → Miss risk building before loss  
✅ Monitor volatility, Greeks, correlation changes

---

## References

- **Kelly (1956):** A New Interpretation of Information Rate
- **Jorion (2007):** Value at Risk (comprehensive VaR treatment)
- **Taleb (2007):** The Black Swan (tail risk)
- **Wilmott (2007):** Paul Wilmott Introduces Quantitative Finance (Greeks)
