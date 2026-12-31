from __future__ import annotations

from pathlib import Path
from typing import Any

import gymnasium as gym
import numpy as np

ACTION_MEANINGS = {0: "Accelerate left", 1: "Do not accelerate (coast)", 2: "Accelerate right"}


def create_env(render_mode: str | None = None):
    """Create the project environment with the standard Gymnasium API."""
    return gym.make("MountainCar-v0", render_mode=render_mode)


def get_env_metadata(env) -> dict[str, Any]:
    spec = env.spec
    obs_space = env.observation_space
    return {
        "env_id": spec.id if spec else "MountainCar-v0",
        "observation_shape": obs_space.shape,
        "position_min": float(obs_space.low[0]),
        "position_max": float(obs_space.high[0]),
        "velocity_min": float(obs_space.low[1]),
        "velocity_max": float(obs_space.high[1]),
        "n_actions": int(env.action_space.n),
        "action_meanings": ACTION_MEANINGS,
        "goal_position": float(getattr(env.unwrapped, "goal_position", 0.5)),
        "goal_velocity": float(getattr(env.unwrapped, "goal_velocity", 0.0)),
        "max_episode_steps": int(getattr(spec, "max_episode_steps", 200)),
        "reward_mechanism": "-1 for each step until the car reaches the goal",
    }


def run_random_baseline(n_episodes: int = 50, seed: int = 42) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for episode in range(1, n_episodes + 1):
        env = create_env()
        obs, _ = env.reset(seed=seed + episode - 1)
        total_reward = 0.0
        max_position = float(obs[0])
        steps = 0
        terminated = truncated = False
        while not (terminated or truncated):
            action = int(env.action_space.sample())
            obs, reward, terminated, truncated, _ = env.step(action)
            total_reward += float(reward)
            steps += 1
            max_position = max(max_position, float(obs[0]))
        records.append({
            "episode": episode,
            "total_reward": total_reward,
            "steps": steps,
            "terminated": bool(terminated),
            "truncated": bool(truncated),
            "success": bool(terminated),
            "final_position": float(obs[0]),
            "max_position": max_position,
            "final_velocity": float(obs[1]),
        })
        env.close()
    return records


def capture_env_frame(seed: int = 42, n_random_steps: int = 15) -> np.ndarray:
    env = create_env(render_mode="rgb_array")
    obs, _ = env.reset(seed=seed)
    frame = env.render()
    for _ in range(n_random_steps):
        obs, _, terminated, truncated, _ = env.step(int(env.action_space.sample()))
        frame = env.render()
        if terminated or truncated:
            break
    env.close()
    return np.asarray(frame)
