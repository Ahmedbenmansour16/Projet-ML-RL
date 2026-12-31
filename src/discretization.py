from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class StateDiscretizer:
    low: np.ndarray
    high: np.ndarray
    bins: tuple[int, int]

    @classmethod
    def from_env(cls, env, bins: tuple[int, int] = (20, 20)) -> "StateDiscretizer":
        if len(bins) != 2 or any(int(b) < 1 for b in bins):
            raise ValueError("bins must contain two positive integers")
        return cls(np.asarray(env.observation_space.low, dtype=float),
                   np.asarray(env.observation_space.high, dtype=float),
                   (int(bins[0]), int(bins[1])))

    def discretize(self, observation) -> tuple[int, int]:
        obs = np.asarray(observation, dtype=float)
        if obs.shape != (2,):
            raise ValueError(f"expected a 2D observation, got shape {obs.shape}")
        scaled = (np.clip(obs, self.low, self.high) - self.low) / (self.high - self.low)
        indices = np.floor(scaled * np.asarray(self.bins)).astype(int)
        indices = np.minimum(indices, np.asarray(self.bins) - 1)
        return int(indices[0]), int(indices[1])
