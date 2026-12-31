from __future__ import annotations

import time

import numpy as np

from .environment import create_env


def train_agent(agent, discretizer, n_episodes=5000, seed=42, max_steps=None):
    env = create_env()
    max_steps = max_steps or getattr(env.spec, "max_episode_steps", 200)
    records = []
    start = time.perf_counter()
    for episode in range(1, n_episodes + 1):
        obs, _ = env.reset(seed=seed + episode - 1)
        state = discretizer.discretize(obs)
        total_reward = 0.0
        max_position = float(obs[0])
        terminated = truncated = False
        steps = 0
        while not (terminated or truncated) and steps < max_steps:
            action = agent.select_action(state, explore=True)
            next_obs, reward, terminated, truncated, _ = env.step(action)
            next_state = discretizer.discretize(next_obs)
            agent.update(state, action, reward, next_state, terminated, truncated)
            state = next_state
            total_reward += float(reward)
            max_position = max(max_position, float(next_obs[0]))
            steps += 1
        agent.decay_epsilon()
        records.append({"episode": episode, "total_reward": total_reward, "steps": steps,
                        "terminated": bool(terminated), "truncated": bool(truncated),
                        "success": bool(terminated), "max_position": max_position,
                        "epsilon": agent.epsilon})
    env.close()
    return records, time.perf_counter() - start


def evaluate_agent(agent, discretizer, n_episodes=50, seed=10000):
    env = create_env()
    records = []
    for episode in range(1, n_episodes + 1):
        obs, _ = env.reset(seed=seed + episode - 1)
        state = discretizer.discretize(obs)
        total_reward = 0.0
        max_position = float(obs[0])
        terminated = truncated = False
        steps = 0
        while not (terminated or truncated):
            action = agent.select_action(state, explore=False)
            next_obs, reward, terminated, truncated, _ = env.step(action)
            state = discretizer.discretize(next_obs)
            total_reward += float(reward)
            max_position = max(max_position, float(next_obs[0]))
            steps += 1
        records.append({"episode": episode, "total_reward": total_reward, "steps": steps,
                        "terminated": bool(terminated), "truncated": bool(truncated),
                        "success": bool(terminated), "max_position": max_position})
    env.close()
    return records
