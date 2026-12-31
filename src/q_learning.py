from __future__ import annotations

from pathlib import Path

import numpy as np


class QLearningAgent:
    def __init__(self, state_bins=(20, 20), n_actions=3, alpha=0.1, gamma=0.99,
                 epsilon=1.0, min_epsilon=0.01, epsilon_decay=0.995, seed=None):
        self.state_bins = tuple(int(x) for x in state_bins)
        self.n_actions = int(n_actions)
        self.alpha = float(alpha)
        self.gamma = float(gamma)
        self.epsilon = float(epsilon)
        self.min_epsilon = float(min_epsilon)
        self.epsilon_decay = float(epsilon_decay)
        self.rng = np.random.default_rng(seed)
        self.q_table = np.zeros((*self.state_bins, self.n_actions), dtype=float)

    def select_action(self, state, explore=True) -> int:
        if explore and self.rng.random() < self.epsilon:
            return int(self.rng.integers(self.n_actions))
        values = self.q_table[state]
        best = np.flatnonzero(values == values.max())
        return int(self.rng.choice(best))

    def update(self, state, action, reward, next_state, terminated=False, truncated=False):
        current = self.q_table[state][action]
        target = float(reward) if terminated else float(reward) + self.gamma * float(np.max(self.q_table[next_state]))
        td_error = target - current
        self.q_table[state][action] = current + self.alpha * td_error
        return float(td_error)

    def decay_epsilon(self):
        self.epsilon = max(self.min_epsilon, self.epsilon * self.epsilon_decay)
        return self.epsilon

    def reset_epsilon(self):
        self.epsilon = 1.0

    def save(self, path):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        np.save(path, self.q_table)

    def load(self, path):
        table = np.load(path)
        expected = (*self.state_bins, self.n_actions)
        if table.shape != expected:
            raise ValueError(f"Q-table shape {table.shape} does not match {expected}")
        self.q_table = table
