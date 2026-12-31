from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

from .discretization import StateDiscretizer
from .environment import create_env, run_random_baseline
from .q_learning import QLearningAgent
from .training import evaluate_agent, train_agent
from .visualization import save_policy_heatmap, save_training_figures

SEEDS = (42, 101, 202, 303, 404)
EXPERIMENT_GROUPS = {
    "discretization": [(10, 10), (20, 20), (30, 30), (40, 40)],
    "learning_rate": [0.1, 0.2],
    "discount_factor": [0.90, 0.95, 0.99, 0.995],
    "epsilon_decay": [0.990, 0.995, 0.999],
}


def _make_agent_and_discretizer(config, seed):
    env = create_env()
    bins = tuple(config.get("bins", (20, 20)))
    discretizer = StateDiscretizer.from_env(env, bins=bins)
    env.close()
    agent = QLearningAgent(state_bins=bins, n_actions=3, alpha=config.get("alpha", 0.1),
                           gamma=config.get("gamma", 0.99), epsilon=1.0,
                           min_epsilon=0.01, epsilon_decay=config.get("epsilon_decay", 0.995), seed=seed)
    return agent, discretizer


def _run_one(config, n_episodes, eval_episodes, seed, csv_path=None):
    agent, discretizer = _make_agent_and_discretizer(config, seed)
    train_records, duration = train_agent(agent, discretizer, n_episodes=n_episodes, seed=seed)
    eval_records = evaluate_agent(agent, discretizer, n_episodes=eval_episodes, seed=10000)
    train_df = pd.DataFrame(train_records)
    eval_df = pd.DataFrame(eval_records)
    if csv_path:
        Path(csv_path).parent.mkdir(parents=True, exist_ok=True)
        train_df.to_csv(csv_path, index=False)
    return {
        "mean_reward": float(eval_df.total_reward.mean()),
        "std_reward": float(eval_df.total_reward.std()),
        "mean_steps": float(eval_df.steps.mean()),
        "std_steps": float(eval_df.steps.std()),
        "success_rate_pct": float(eval_df.success.mean() * 100),
        "mean_max_position": float(eval_df.max_position.mean()),
        "duration_sec": duration,
        "train_records": train_records,
        "agent": agent,
    }


def run_baseline_experiment(n_episodes=10000, eval_episodes=50, seed=42):
    root = Path(__file__).resolve().parents[1]
    csv_dir, fig_dir, log_dir = root / "results/csv", root / "results/figures", root / "results/experiment_logs"
    csv_dir.mkdir(parents=True, exist_ok=True); fig_dir.mkdir(parents=True, exist_ok=True); log_dir.mkdir(parents=True, exist_ok=True)
    config = {"bins": (20, 20), "alpha": 0.1, "gamma": 0.99, "epsilon_decay": 0.995}
    result = _run_one(config, n_episodes, eval_episodes, seed, csv_dir / "03_baseline_training.csv")
    pd.DataFrame(evaluate_agent(result["agent"], _make_agent_and_discretizer(config, seed)[1], eval_episodes, 10000)).to_csv(csv_dir / "03_baseline_evaluation.csv", index=False)
    save_training_figures(result["train_records"], fig_dir, "03_baseline")
    save_policy_heatmap(result["agent"].q_table, fig_dir / "04_q_table_policy_heatmap.png")
    last = pd.DataFrame(result["train_records"]).tail(100)
    log = {"total_duration_sec": result["duration_sec"], "overall_success_rate_pct": float(pd.DataFrame(result["train_records"]).success.mean() * 100),
           "last_100_mean_reward": float(last.total_reward.mean()), "last_100_mean_steps": float(last.steps.mean()),
           "final_epsilon": float(last.epsilon.iloc[-1])}
    (log_dir / "03_baseline_log.json").write_text(json.dumps(log, indent=2), encoding="utf-8")
    return result


def run_all_hyperparameter_experiments(n_episodes=5000, eval_episodes=50, max_workers=1):
    root = Path(__file__).resolve().parents[1]
    csv_dir, sweep_dir, fig_dir = root / "results/csv", root / "results/csv/sweep", root / "results/figures"
    csv_dir.mkdir(parents=True, exist_ok=True); sweep_dir.mkdir(parents=True, exist_ok=True); fig_dir.mkdir(parents=True, exist_ok=True)
    configs = [("discretization", b, {"bins": b}) for b in EXPERIMENT_GROUPS["discretization"]]
    configs += [("learning_rate", str(a), {"alpha": a}) for a in EXPERIMENT_GROUPS["learning_rate"]]
    configs += [("discount_factor", str(g), {"gamma": g}) for g in EXPERIMENT_GROUPS["discount_factor"]]
    configs += [("epsilon_decay", str(d), {"epsilon_decay": d}) for d in EXPERIMENT_GROUPS["epsilon_decay"]]
    rows, all_runs = [], []
    for group, value, override in configs:
        config = {"bins": (20, 20), "alpha": 0.1, "gamma": 0.99, "epsilon_decay": 0.995, **override}
        config_id = f"{group}_{str(value).replace(' ', '').replace('(', '').replace(')', '').replace(',', 'x')}"
        evals = []
        for seed in SEEDS:
            result = _run_one(config, n_episodes, eval_episodes, seed, sweep_dir / f"{config_id}_seed{seed}.csv")
            evals.append(result)
            all_runs.append({"config_id": config_id, "label": f"{group}={value}", "seed": seed, **{k: result[k] for k in ["mean_reward", "std_reward", "mean_steps", "std_steps", "success_rate_pct", "mean_max_position"]}})
        rows.append({"config_id": config_id, "label": f"{group}={value}", "n_episodes": eval_episodes, "eval_seed": 10000,
                     "mean_reward": np.mean([x["mean_reward"] for x in evals]), "std_reward": np.mean([x["std_reward"] for x in evals]),
                     "mean_steps": np.mean([x["mean_steps"] for x in evals]), "std_steps": np.mean([x["std_steps"] for x in evals]),
                     "success_rate_pct": np.mean([x["success_rate_pct"] for x in evals]), "mean_max_position": np.mean([x["mean_max_position"] for x in evals])})
    summary = pd.DataFrame(rows); runs = pd.DataFrame(all_runs)
    summary.to_csv(csv_dir / "03_hyperparameter_evaluation_summary.csv", index=False)
    runs.to_csv(csv_dir / "03_sweep_all_runs_eval.csv", index=False)

    generate_comparison_figures(summary, fig_dir)
    return summary


def generate_comparison_figures(summary, fig_dir=None):
    import matplotlib.pyplot as plt
    root = Path(__file__).resolve().parents[1]
    fig_dir = Path(fig_dir or root / "results/figures")
    fig_dir.mkdir(parents=True, exist_ok=True)
    figure_names = {"discretization": "03_compare_discretization.png", "learning_rate": "03_compare_learning_rate.png",
                    "discount_factor": "03_compare_discount_factor.png", "epsilon_decay": "03_compare_epsilon_decay.png"}
    for group, filename in figure_names.items():
        group_df = summary[summary["label"].str.startswith(group + "=")]
        fig, ax = plt.subplots(figsize=(10, 5.5))
        ax.bar(group_df["label"].str.split("=").str[-1], group_df["success_rate_pct"], color="#22d3ee")
        ax.set_ylim(0, 105); ax.set_ylabel("Success rate (%)"); ax.set_title(f"Hyperparameter comparison: {group}")
        ax.grid(axis="y", alpha=0.25); fig.tight_layout(); fig.savefig(fig_dir / filename, dpi=150); plt.close(fig)
    baseline = pd.DataFrame(run_random_baseline(n_episodes=50, seed=42))
    fig, ax = plt.subplots(figsize=(10, 5.5))
    ax.bar(["Random policy", "Q-Learning"], [baseline.total_reward.mean(), summary.mean_reward.max()], color=["#8b5cf6", "#22d3ee"])
    ax.set_ylabel("Mean evaluation reward"); ax.set_title("Random policy vs Q-Learning")
    fig.tight_layout(); fig.savefig(fig_dir / "03_evaluation_comparison.png", dpi=150); plt.close(fig)


def run_fair_comparison(n_episodes=10000, eval_episodes=50):
    """Run the controlled alpha=0.1 vs alpha=0.2 comparison used by notebook 04."""
    import matplotlib.pyplot as plt

    root = Path(__file__).resolve().parents[1]
    csv_dir, fig_dir = root / "results/csv", root / "results/figures"
    csv_dir.mkdir(parents=True, exist_ok=True); fig_dir.mkdir(parents=True, exist_ok=True)
    run_rows = []
    summaries = []
    policies = {}
    for alpha in (0.1, 0.2):
        eval_results = []
        for seed in SEEDS:
            config = {"bins": (20, 20), "alpha": alpha, "gamma": 0.99, "epsilon_decay": 0.995}
            result = _run_one(config, n_episodes, eval_episodes, seed)
            policies[alpha] = result["agent"].q_table.copy()
            eval_results.append(result)
            run_rows.append({"alpha": alpha, "seed": seed, "n_episodes": n_episodes,
                             **{k: result[k] for k in ["mean_reward", "std_reward", "mean_steps", "std_steps", "success_rate_pct", "mean_max_position"]}})
        summaries.append({"alpha": alpha, "n_episodes": n_episodes, "eval_episodes": eval_episodes,
                          "mean_reward": np.mean([r["mean_reward"] for r in eval_results]),
                          "std_reward": np.mean([r["std_reward"] for r in eval_results]),
                          "mean_steps": np.mean([r["mean_steps"] for r in eval_results]),
                          "success_rate_pct": np.mean([r["success_rate_pct"] for r in eval_results])})
    runs_df = pd.DataFrame(run_rows)
    summary_df = pd.DataFrame(summaries)
    runs_df.to_csv(csv_dir / "04_fair_comparison_runs.csv", index=False)
    summary_df.to_csv(csv_dir / "04_fair_comparison_summary.csv", index=False)
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(["alpha = 0.1", "alpha = 0.2"], summary_df["success_rate_pct"], color=["#8b5cf6", "#22d3ee"])
    ax.set_ylim(0, 105); ax.set_ylabel("Success rate (%)"); ax.set_title("Success rate, 10,000 training episodes")
    fig.tight_layout(); fig.savefig(fig_dir / "04_fair_comparison_alpha.png", dpi=150); plt.close(fig)
    save_policy_heatmap(policies[0.1], fig_dir / "04_q_table_policy_heatmap.png")
    return runs_df, summary_df
