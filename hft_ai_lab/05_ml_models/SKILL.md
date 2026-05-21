---
name: Production ML Models for HFT
description: SKILL — Build, train, and deploy price prediction and regime detection models
module: 05_ml_models
---

# 🤖 SKILL — Production ML Models for HFT

## Overview
This module houses **supervised and unsupervised models** for:
- **Price direction prediction** (next-tick up/down/flat)
- **Market regime detection** (bullish/bearish/choppy states)
- **RL-based execution** (optimal order placement agent)

Key difference from research: **production models must be reproducible, fast, and robust to live data.**

---

## Price Direction Models

### 1. Gradient Boosting (XGBoost / LightGBM)

**Why:** Fast, interpretable (SHAP values), handles non-linear relationships.

```python
import lightgbm as lgb
from sklearn.model_selection import train_test_split

class GBMPriceModel:
    def __init__(self, n_estimators: int = 100, max_depth: int = 5):
        self.model = lgb.LGBMClassifier(
            n_estimators=n_estimators,
            max_depth=max_depth,
            num_leaves=31,
            learning_rate=0.05,
            random_state=42,
            num_threads=-1  # Use all CPUs
        )
        self.feature_names = []
    
    def train(self, X: np.ndarray, y: np.ndarray, 
              validation_split: float = 0.2):
        """Train on features → labels."""
        X_train, X_val, y_train, y_val = train_test_split(
            X, y, test_size=validation_split, random_state=42
        )
        
        self.model.fit(
            X_train, y_train,
            eval_set=[(X_val, y_val)],
            early_stopping_rounds=10,
            verbose=10
        )
    
    def predict(self, X: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """Predict class + probabilities."""
        pred_class = self.model.predict(X)
        pred_proba = self.model.predict_proba(X)
        return pred_class, pred_proba
    
    def get_feature_importance(self) -> Dict[str, float]:
        """SHAP-like feature importance."""
        return dict(zip(
            self.feature_names,
            self.model.feature_importances_
        ))
```

**Inference latency:** ~100–500 μs per sample (batch prediction faster)

### 2. LSTM (PyTorch)

**Why:** Captures sequential patterns (tick order flow, microstructure momentum).

```python
import torch
import torch.nn as nn

class LSTMPriceModel(nn.Module):
    def __init__(self, input_size: int = 20, hidden_size: int = 64, 
                 num_layers: int = 2, dropout: float = 0.3):
        super().__init__()
        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            dropout=dropout,
            batch_first=True
        )
        self.fc = nn.Sequential(
            nn.Linear(hidden_size, 32),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(32, 3)  # 3 classes
        )
    
    def forward(self, x):
        """x shape: (batch_size, seq_len, input_size)"""
        _, (h_n, _) = self.lstm(x)
        # Use final hidden state
        out = self.fc(h_n[-1])
        return out
    
    def predict(self, x_seq: np.ndarray) -> Tuple[int, np.ndarray]:
        """Predict from sequence."""
        x_tensor = torch.tensor(x_seq, dtype=torch.float32).unsqueeze(0)
        with torch.no_grad():
            logits = self.forward(x_tensor)
            proba = torch.softmax(logits, dim=1)[0].numpy()
        
        pred_class = np.argmax(proba)
        return pred_class, proba
```

**Training:** On 60 sec of historical sequences  
**Inference:** ~500 μs per sequence (GPU: ~50 μs)

### 3. Transformer (Attention)

**Why:** Self-attention captures which ticks are most relevant for prediction.

```python
import torch.nn.functional as F

class TransformerPriceModel(nn.Module):
    def __init__(self, input_size: int = 20, d_model: int = 64, 
                 n_heads: int = 4, n_layers: int = 2):
        super().__init__()
        self.embedding = nn.Linear(input_size, d_model)
        encoder_layer = nn.TransformerEncoderLayer(
            d_model=d_model,
            nhead=n_heads,
            dim_feedforward=256,
            batch_first=True,
            dropout=0.1
        )
        self.encoder = nn.TransformerEncoder(encoder_layer, num_layers=n_layers)
        self.fc = nn.Linear(d_model, 3)
    
    def forward(self, x):
        """x shape: (batch, seq_len, input_size)"""
        # Embed to d_model
        x = self.embedding(x)
        # Transformer encoder
        x = self.encoder(x)
        # Take last position, classify
        out = self.fc(x[:, -1, :])
        return out
```

**Inference:** ~1–2 ms per sequence (GPU: ~100 μs)

---

## Regime Detection

### 1. Hidden Markov Model (HMM)

```python
from hmmlearn import hmm

class MarketRegimeHMM:
    def __init__(self, n_regimes: int = 3):
        self.model = hmm.GaussianHMM(n_components=n_regimes, random_state=42)
        self.regime_names = ['Bullish', 'Bearish', 'Choppy']
    
    def train(self, observations: np.ndarray):
        """Train HMM on price returns."""
        # Reshape to (n_samples, n_features)
        obs = observations.reshape(-1, 1)
        self.model.fit(obs)
    
    def get_regime(self, price_sequence: np.ndarray) -> str:
        """Classify current regime."""
        obs = price_sequence.reshape(-1, 1)
        # Predict hidden state at final step
        hidden_states = self.model.predict(obs)
        current_regime = hidden_states[-1]
        return self.regime_names[current_regime]
    
    def get_transition_probs(self) -> np.ndarray:
        """Markov transition matrix."""
        return self.model.transmat_
```

**Inference:** ~100 μs  
**Retraining:** Every 1 hour or 100k ticks

### 2. Bayesian Online Changepoint Detection (BOCPD)

Detect **volatility regime shifts** in real-time without retraining.

```python
class VolatilityChangePointDetector:
    def __init__(self, hazard_rate: float = 1.0 / 500):
        self.hazard_rate = hazard_rate  # Expected run-length before switch
        self.model = None
    
    def evaluate_predictive(self, data: np.ndarray):
        """Compute predictive distribution given data."""
        # Implement BOCPD step
        # Returns: growth rate of variance, changepoint probability
        pass
    
    def detect_change(self, new_return: float) -> Tuple[float, bool]:
        """Detect if volatility regime changed."""
        changepoint_prob = self.evaluate_predictive(np.array([new_return]))
        threshold = 0.5
        changed = changepoint_prob > threshold
        return changepoint_prob, changed
```

---

## RL Execution (DQN)

**Goal:** Agent learns to minimize market impact during order execution.

### Market Environment
```python
import gymnasium as gym
from gymnasium import spaces

class OrderExecutionEnv(gym.Env):
    """OpenAI Gym environment for TWAP execution."""
    
    def __init__(self, total_qty: float, price_path: np.ndarray, 
                 bid_ask_spread: float = 0.01):
        super().__init__()
        self.total_qty = total_qty
        self.price_path = price_path
        self.spread = bid_ask_spread
        self.current_step = 0
        self.executed_qty = 0.0
        
        # Action: fraction of remaining qty to execute now [0, 1]
        self.action_space = spaces.Box(low=0, high=1, shape=(1,), dtype=np.float32)
        
        # Observation: [remaining_qty, time_remaining, mid_price, volatility]
        self.observation_space = spaces.Box(low=-np.inf, high=np.inf, shape=(4,))
    
    def step(self, action: np.ndarray):
        """Execute fraction of remaining qty."""
        frac_to_execute = action[0]
        qty_to_execute = frac_to_execute * (self.total_qty - self.executed_qty)
        
        # Execution price (assume we hit bid-ask)
        exec_price = self.price_path[self.current_step] - self.spread / 2
        
        # Cost: realized price vs. final price (regret)
        final_price = self.price_path[-1]
        cost = (exec_price - final_price) * qty_to_execute
        
        self.executed_qty += qty_to_execute
        self.current_step += 1
        
        # Reward: negative cost (RL maximizes reward)
        reward = -cost
        
        done = (self.executed_qty >= self.total_qty or 
                self.current_step >= len(self.price_path))
        
        obs = self._get_observation()
        return obs, reward, done, {}
    
    def _get_observation(self) -> np.ndarray:
        remaining = self.total_qty - self.executed_qty
        time_remain = len(self.price_path) - self.current_step
        mid = self.price_path[self.current_step]
        vol = np.std(np.diff(self.price_path[-60:]))
        
        return np.array([remaining, time_remain, mid, vol], dtype=np.float32)
    
    def reset(self):
        self.current_step = 0
        self.executed_qty = 0.0
        return self._get_observation()
```

### DQN Agent
```python
from stable_baselines3 import DQN

def train_execution_agent(env: OrderExecutionEnv, steps: int = 100000):
    model = DQN(
        policy='MlpPolicy',
        env=env,
        learning_rate=1e-3,
        buffer_size=10000,
        exploration_fraction=0.3,
        verbose=1
    )
    model.learn(total_timesteps=steps)
    return model

# Deploy agent
agent = train_execution_agent(env)
for step in range(n_steps):
    action, _ = agent.predict(obs)
    obs, reward, done, _ = env.step(action)
```

---

## Model Deployment Checklist

- [ ] **Latency budget:** < 10 ms for inference (including I/O)
- [ ] **Memory footprint:** Fits in L3 cache if possible
- [ ] **Numerical stability:** Test with extreme market conditions
- [ ] **Data drift detection:** Monitor prediction confidence over time
- [ ] **Model versioning:** Save checkpoints; easy rollback if broken
- [ ] **Logging:** Log all predictions + features for analysis
- [ ] **Retraining schedule:** Hourly/daily vs. live adaptive

---

## Monitoring & Retraining

```python
class ModelMonitor:
    def __init__(self, model, retraining_interval: int = 86400):  # 1 day
        self.model = model
        self.retraining_interval = retraining_interval
        self.last_retrain_ts = time.time_ns()
        self.prediction_log = []
    
    def should_retrain(self) -> bool:
        elapsed = (time.time_ns() - self.last_retrain_ts) / 1e9
        return elapsed > self.retraining_interval
    
    def log_prediction(self, pred_class: int, actual: int):
        """Track accuracy over time."""
        correct = pred_class == actual
        self.prediction_log.append(correct)
        
        # Check for accuracy degradation
        if len(self.prediction_log) > 1000:
            recent_accuracy = np.mean(self.prediction_log[-1000:])
            if recent_accuracy < 0.45:  # Below 45% accuracy
                logging.warning(f"Model accuracy degraded: {recent_accuracy:.2%}")
                return True
        return False
```

---

## References

- **LightGBM documentation:** https://lightgbm.readthedocs.io
- **PyTorch RNN tutorial:** https://pytorch.org/tutorials
- **Stable Baselines 3:** https://stable-baselines3.readthedocs.io
- **De Prado (2018):** Advances in Financial Machine Learning (Part II)
