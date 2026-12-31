from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def save_training_figures(records, output_dir, prefix="03_baseline"):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(records)
    series = [
        ("cumulative_reward", df["total_reward"].to_numpy(), "Reward per episode", "Reward"),
        ("moving_avg_reward", df["total_reward"].rolling(200, min_periods=1).mean(), "Moving average reward", "Reward"),
        ("epsilon_decay", df["epsilon"], "Epsilon decay", "Epsilon"),
        ("steps_per_episode", df["steps"], "Steps per episode", "Steps"),
        ("max_position", df["max_position"], "Maximum position", "Position"),
    ]
    for suffix, values, title, ylabel in series:
        fig, ax = plt.subplots(figsize=(10, 5))
        ax.plot(df["episode"], values)
        ax.set(title=title, xlabel="Episode", ylabel=ylabel)
        ax.grid(alpha=0.3)
        fig.tight_layout()
        fig.savefig(output_dir / f"{prefix}_{suffix}.png", dpi=150)
        plt.close(fig)


def save_policy_heatmap(q_table, output_path):
    policy = np.argmax(q_table, axis=-1)
    fig, ax = plt.subplots(figsize=(8, 5))
    im = ax.imshow(policy.T, origin="lower", aspect="auto", cmap="viridis")
    ax.set(xlabel="Position bin", ylabel="Velocity bin", title="Greedy policy argmax Q(s,a)")
    fig.colorbar(im, ax=ax, label="Action (0 left, 1 coast, 2 right)")
    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)
