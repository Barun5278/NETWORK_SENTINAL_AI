# -*- coding: utf-8 -*-
"""Lightweight CPU-friendly GRU and LSTM World Models for temporal attack forecasting."""

import logging
from typing import Tuple, Dict, Any, Optional
import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import TensorDataset, DataLoader

logger = logging.getLogger(__name__)


class TemporalWorldModel(nn.Module):
    """Deep recurrent network modeling network-state transition dynamics
    to jointly forecast future attack traffic volume and threat occurrence probability.
    """

    def __init__(
        self,
        input_dim: int = 15,
        hidden_dim: int = 48,
        num_layers: int = 1,
        rnn_type: str = "gru",
        dropout: float = 0.1
    ):
        super().__init__()
        self.input_dim = input_dim
        self.hidden_dim = hidden_dim
        self.num_layers = num_layers
        self.rnn_type = rnn_type.lower()

        drop_val = dropout if num_layers > 1 else 0.0

        if self.rnn_type == "lstm":
            self.rnn = nn.LSTM(
                input_size=input_dim,
                hidden_size=hidden_dim,
                num_layers=num_layers,
                batch_first=True,
                dropout=drop_val
            )
        else:
            self.rnn = nn.GRU(
                input_size=input_dim,
                hidden_size=hidden_dim,
                num_layers=num_layers,
                batch_first=True,
                dropout=drop_val
            )

        # Shared representation projection
        self.shared_fc = nn.Sequential(
            nn.Linear(hidden_dim, 32),
            nn.ReLU(),
            nn.Dropout(dropout)
        )

        # Multi-task Head 1: Future attack volume (regression >= 0)
        self.volume_head = nn.Sequential(
            nn.Linear(32, 16),
            nn.ReLU(),
            nn.Linear(16, 1),
            nn.ReLU()  # Enforces non-negative volume prediction
        )

        # Multi-task Head 2: Future threat probability (binary classification in [0, 1])
        self.threat_head = nn.Sequential(
            nn.Linear(32, 16),
            nn.ReLU(),
            nn.Linear(16, 1),
            nn.Sigmoid()
        )

    def forward(self, x: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        """
        Args:
            x: Tensor of shape (batch_size, sequence_length, input_dim).
        Returns:
            Tuple of (pred_volume, pred_threat_probability).
        """
        if self.rnn_type == "lstm":
            out, (hn, cn) = self.rnn(x)
        else:
            out, hn = self.rnn(x)

        # Use last step hidden state: out[:, -1, :]
        last_hidden = out[:, -1, :]
        shared_feat = self.shared_fc(last_hidden)

        pred_volume = self.volume_head(shared_feat).squeeze(-1)
        pred_threat = self.threat_head(shared_feat).squeeze(-1)

        return pred_volume, pred_threat


class WorldModelForecaster:
    """CPU-optimized trainer and inference wrapper for TemporalWorldModel."""

    def __init__(
        self,
        input_dim: int = 15,
        hidden_dim: int = 48,
        num_layers: int = 1,
        rnn_type: str = "gru",
        lr: float = 0.003,
        batch_size: int = 32,
        epochs: int = 25,
        lambda_threat: float = 1.0,
        random_seed: int = 42
    ):
        torch.manual_seed(random_seed)
        np.random.seed(random_seed)

        self.model = TemporalWorldModel(
            input_dim=input_dim,
            hidden_dim=hidden_dim,
            num_layers=num_layers,
            rnn_type=rnn_type
        )
        self.rnn_type = rnn_type
        self.lr = lr
        self.batch_size = batch_size
        self.epochs = epochs
        self.lambda_threat = lambda_threat
        self.is_fitted = False

    def fit(
        self,
        X_train: np.ndarray,
        y_vol_train: np.ndarray,
        y_threat_train: np.ndarray,
        X_val: Optional[np.ndarray] = None,
        y_vol_val: Optional[np.ndarray] = None,
        y_threat_val: Optional[np.ndarray] = None
    ) -> Dict[str, Any]:
        """Train the neural world model using joint multi-task loss."""
        self.model.train()
        optimizer = torch.optim.Adam(self.model.parameters(), lr=self.lr, weight_decay=1e-4)
        mse_loss_fn = nn.MSELoss()
        bce_loss_fn = nn.BCELoss()

        # Build DataLoaders
        t_x = torch.from_numpy(X_train).float()
        t_y_vol = torch.from_numpy(y_vol_train).float()
        t_y_threat = torch.from_numpy(y_threat_train).float()

        train_ds = TensorDataset(t_x, t_y_vol, t_y_threat)
        train_loader = DataLoader(train_ds, batch_size=self.batch_size, shuffle=True)

        has_val = X_val is not None and len(X_val) > 0
        if has_val:
            v_x = torch.from_numpy(X_val).float()
            v_y_vol = torch.from_numpy(y_vol_val).float()
            v_y_threat = torch.from_numpy(y_threat_val).float()

        history = {"train_loss": [], "val_loss": []}
        best_val_loss = float("inf")
        best_weights = None

        logger.info(f"Training {self.rnn_type.upper()} World Model for {self.epochs} epochs on CPU...")

        for epoch in range(1, self.epochs + 1):
            self.model.train()
            running_loss = 0.0

            for bx, by_vol, by_threat in train_loader:
                optimizer.zero_grad()
                pred_vol, pred_threat = self.model(bx)

                # Normalize volume scale in loss calculation for stable gradient dynamics
                vol_loss = mse_loss_fn(pred_vol / 100.0, by_vol / 100.0)
                threat_loss = bce_loss_fn(pred_threat, by_threat)
                total_loss = vol_loss + self.lambda_threat * threat_loss

                total_loss.backward()
                optimizer.step()
                running_loss += total_loss.item() * len(bx)

            epoch_train_loss = running_loss / len(train_ds)
            history["train_loss"].append(epoch_train_loss)

            # Validation step
            if has_val:
                self.model.eval()
                with torch.no_grad():
                    val_pred_vol, val_pred_threat = self.model(v_x)
                    val_vol_loss = mse_loss_fn(val_pred_vol / 100.0, v_y_vol / 100.0)
                    val_threat_loss = bce_loss_fn(val_pred_threat, v_y_threat)
                    val_total_loss = float((val_vol_loss + self.lambda_threat * val_threat_loss).item())
                    history["val_loss"].append(val_total_loss)

                    if val_total_loss < best_val_loss:
                        best_val_loss = val_total_loss
                        best_weights = {k: v.cpu().clone() for k, v in self.model.state_dict().items()}

        if best_weights is not None:
            self.model.load_state_dict(best_weights)

        self.is_fitted = True
        logger.info(f"{self.rnn_type.upper()} training complete. Final train loss: {history['train_loss'][-1]:.4f}")
        return history

    def predict(self, X: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """Generate volume forecast and threat probability for input sequence tensor."""
        self.model.eval()
        with torch.no_grad():
            t_x = torch.from_numpy(X).float()
            pred_vol, pred_threat = self.model(t_x)
            return pred_vol.numpy(), pred_threat.numpy()
