"""Sample test module to demonstrate test structure."""

import pytest
import numpy as np
from dataclasses import dataclass


# Test fixtures (reusable test data)
@pytest.fixture
def sample_tick_data():
    """Sample tick data for testing."""
    return {
        'bid': 100.0,
        'ask': 100.01,
        'bid_size': 1000.0,
        'ask_size': 800.0,
        'last': 100.005,
        'volume': 500.0,
    }


@pytest.fixture
def sample_price_series():
    """Sample price series for testing."""
    return np.array([100.0, 100.05, 100.02, 100.10, 100.08])


class TestFeatureNormalization:
    """Test feature normalization."""
    
    def test_queue_imbalance_range(self, sample_tick_data):
        """Queue imbalance should be in [-1, 1]."""
        bid_size = sample_tick_data['bid_size']
        ask_size = sample_tick_data['ask_size']
        
        imbalance = (bid_size - ask_size) / (bid_size + ask_size)
        
        assert -1 <= imbalance <= 1, f"Imbalance out of range: {imbalance}"
    
    def test_bid_ask_relationship(self, sample_tick_data):
        """Bid should be < ask."""
        assert sample_tick_data['bid'] < sample_tick_data['ask'], \
            "Bid >= ask (inverted quote)"


class TestPerformanceMetrics:
    """Test performance calculation."""
    
    def test_sharpe_ratio_positive_returns(self):
        """Sharpe ratio should be positive for positive returns."""
        returns = np.array([0.01, 0.02, 0.015, 0.018, 0.02])
        
        mean_return = np.mean(returns)
        std_return = np.std(returns)
        sharpe = (mean_return * 252) / (std_return * np.sqrt(252))
        
        assert sharpe > 0, "Sharpe ratio should be positive"
    
    def test_max_drawdown_calculation(self):
        """Max drawdown should be negative."""
        equity_curve = np.array([1000, 1100, 1050, 1200, 1100])
        
        running_max = np.maximum.accumulate(equity_curve)
        drawdown = (equity_curve - running_max) / running_max
        max_dd = np.min(drawdown)
        
        assert max_dd <= 0, "Max drawdown should be negative or zero"


class TestOrderValidation:
    """Test order validation."""
    
    def test_valid_order_state_transition(self):
        """Test valid order state transitions."""
        from enum import Enum
        
        class OrderState(Enum):
            NEW = 'NEW'
            ACKNOWLEDGED = 'ACK'
            FILLED = 'FILLED'
        
        valid_transitions = {
            OrderState.NEW: [OrderState.ACKNOWLEDGED],
            OrderState.ACKNOWLEDGED: [OrderState.FILLED],
        }
        
        # Test valid transition
        assert OrderState.ACKNOWLEDGED in valid_transitions[OrderState.NEW]
    
    def test_invalid_order_state_transition(self):
        """Test invalid order state transition."""
        from enum import Enum
        
        class OrderState(Enum):
            NEW = 'NEW'
            FILLED = 'FILLED'
        
        valid_transitions = {
            OrderState.NEW: [OrderState.FILLED],
        }
        
        # Check invalid transition
        assert OrderState.FILLED not in valid_transitions.get(OrderState.FILLED, [])


class TestDataQuality:
    """Test data quality checks."""
    
    def test_no_inverted_quotes(self, sample_tick_data):
        """Bid should never exceed ask."""
        assert sample_tick_data['bid'] < sample_tick_data['ask']
    
    def test_positive_spread(self, sample_tick_data):
        """Spread should be positive."""
        spread = sample_tick_data['ask'] - sample_tick_data['bid']
        assert spread > 0, f"Negative or zero spread: {spread}"
    
    def test_monotonic_timestamps(self):
        """Timestamps should be strictly increasing."""
        timestamps = np.array([1000, 1100, 1200, 1300])
        diffs = np.diff(timestamps)
        assert np.all(diffs > 0), "Timestamps not strictly increasing"


# Parametrized tests
@pytest.mark.parametrize("threshold, imbalance, expected", [
    (0.5, 0.6, True),   # Should signal
    (0.5, 0.4, False),  # Should not signal
    (0.5, -0.6, True),  # Opposite direction
])
def test_signal_threshold(threshold, imbalance, expected):
    """Test signal generation with various imbalances."""
    should_signal = abs(imbalance) > threshold
    assert should_signal == expected


# Performance / benchmark test
def test_feature_computation_speed(benchmark, sample_price_series):
    """Benchmark feature computation latency."""
    def compute_returns():
        return np.diff(sample_price_series) / sample_price_series[:-1]
    
    result = benchmark(compute_returns)
    assert len(result) == len(sample_price_series) - 1


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
