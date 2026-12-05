"""Estimate the effect of the Neighbors letter on household turnout."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.stats import t


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RESULTS = ROOT / "results"
ARMS = ["Self", "Neighbors"]
ARM_COLORS = ["#566979", "#00786e"]
RANDOMIZATION_DRAWS = 19_999
RANDOMIZATION_SEED = 2006


def load_sample() -> tuple[pd.DataFrame, pd.DataFrame]:
    sample = pd.read_csv(DATA / "households.csv")
    if sample.isna().any().any() or sample["household_id"].duplicated().any():
        raise ValueError("The prepared sample must have one complete row per household.")
    overlap = sample.groupby("block_id")["arm"].transform("nunique").eq(2)
    if set(sample["arm"]) != set(ARMS) or not overlap.eq(sample["both_arms_in_block"]).all():
        raise ValueError("Treatment labels or overlap markers do not match the sample.")
    sample["neighbors"] = sample["arm"].eq("Neighbors").astype(int)
    return sample, sample.loc[overlap].copy()


def contrast(label: str, coefficient: float, se: float, df: int) -> dict:
    statistic = coefficient / se
    critical = t.ppf(0.975, df)
    return {
        "model": label,
        "effect_pp": float(100 * coefficient),
        "se_pp": float(100 * se),
        "ci_low_pp": float(100 * (coefficient - critical * se)),
        "ci_high_pp": float(100 * (coefficient + critical * se)),
        "t": float(statistic),
        "df": df,
        "p_value": float(2 * t.sf(abs(statistic), df)),
    }


def blocked_ols(sample: pd.DataFrame, outcome: str, label: str, controls: tuple[str, ...] = ()) -> dict:
    """Use block demeaning to fit OLS with block fixed effects."""
    regressors = ["neighbors", *controls]
    selected = sample[[outcome, *regressors]]
    block_means = selected.groupby(sample["block_id"]).transform("mean")
    within = selected - block_means
    groups = sample["block_id"]
    n = len(sample)
    g = groups.nunique()
    k = g + len(regressors)

    model = sm.OLS(within[outcome], within[regressors]).fit()
    if model.model.rank != len(regressors):
        raise ValueError("The within-block regressors must have full rank.")
    robust = model.get_robustcov_results(cov_type="cluster", groups=groups, use_correction=False)
    correction = (g / (g - 1)) * ((n - 1) / (n - k))
    se_cluster = np.sqrt(robust.cov_params()[0, 0] * correction)
    se_classical = model.bse["neighbors"] * np.sqrt((n - len(regressors)) / (n - k))
    fitted = model.fittedvalues + block_means[outcome]
    return {
        **contrast(label, model.params["neighbors"], se_cluster, g - 1),
        "classical_se_pp": float(100 * se_classical),
        "households": n,
        "blocks": g,
        "fitted_outside_unit_interval": int((~fitted.between(-1e-12, 1 + 1e-12)).sum()),
    }


def unadjusted_ols(sample: pd.DataFrame, outcome: str, label: str) -> dict:
    groups = sample["block_id"]
    g = groups.nunique()
    design = sm.add_constant(sample["neighbors"])
    model = sm.OLS(sample[outcome], design).fit(cov_type="cluster", cov_kwds={"groups": groups})
    return {
        **contrast(label, model.params["neighbors"], model.bse["neighbors"], g - 1),
        "households": len(sample),
        "blocks": g,
    }


def randomization_check(sample: pd.DataFrame, observed: float) -> dict:
    """Test the sharp null by reassigning the two letters within each block."""
    blocks = sample.groupby("block_id").agg(
        size=("neighbors", "size"),
        treated=("neighbors", "sum"),
        successes=("both_voted_2006", "sum"),
    )
    size, treated, successes = blocks[["size", "treated", "successes"]].to_numpy().T
    numerator_mean = np.sum(treated * successes / size)
    denominator = np.sum(treated * (size - treated) / size)
    count = 0
    rng = np.random.default_rng(RANDOMIZATION_SEED)
    for start in range(0, RANDOMIZATION_DRAWS, 256):
        batch = min(256, RANDOMIZATION_DRAWS - start)
        simulated = rng.hypergeometric(successes, size - successes, treated, size=(batch, len(blocks)))
        estimates = (simulated.sum(axis=1) - numerator_mean) / denominator
        count += int(np.count_nonzero(np.abs(estimates) >= abs(observed) - 1e-12))
    return {
        "two_sided_p_value": (count + 1) / (RANDOMIZATION_DRAWS + 1),
        "draws_as_extreme": count,
        "draws": RANDOMIZATION_DRAWS,
        "seed": RANDOMIZATION_SEED,
    }


def outcome_summary(sample: pd.DataFrame) -> pd.DataFrame:
    counts = pd.crosstab(sample["arm"], sample["votes_2006"]).reindex(index=ARMS, columns=[0, 1, 2], fill_value=0)
    counts.columns = ["neither", "one", "both"]
    counts.index.name = "arm"
    counts["households"] = counts.sum(axis=1)
    for outcome in ["neither", "one", "both"]:
        counts[f"{outcome}_pct"] = 100 * counts[outcome] / counts["households"]
    counts["prior_vote_pct"] = sample.groupby("arm")["votes_2004"].mean() * 50
    counts["unadjusted_residual_variance"] = sample.groupby("arm")["both_voted_2006"].var()
    return counts.reset_index()


def plot_turnout(summary: pd.DataFrame) -> None:
    fig, axis = plt.subplots(figsize=(8, 4.7), layout="constrained")
    x = np.arange(3)
    width = 0.32
    for index, row in summary.iterrows():
        bars = axis.bar(x + (index - 0.5) * width, row[["neither_pct", "one_pct", "both_pct"]].astype(float),
                        width, color=ARM_COLORS[index], label=row["arm"], zorder=3)
        axis.bar_label(bars, fmt="%.1f%%", padding=4, color="#162731", fontsize=10)
    axis.set_xticks(x, ["Neither voter", "One voter", "Both voters"])
    axis.set_ylim(0, 64)
    axis.set_ylabel("Share of households (%)")
    axis.set_title("How many people voted in each household?", loc="left", weight="bold", pad=15)
    axis.legend(frameon=False, loc="upper right")
    axis.grid(axis="y", color="#e0e7e7", zorder=0)
    axis.spines[["top", "right", "left"]].set_visible(False)
    axis.tick_params(length=0)
    fig.savefig(RESULTS / "turnout_by_letter.png", dpi=200)
    plt.close(fig)


def plot_effects(estimates: list[dict]) -> None:
    fig, axis = plt.subplots(figsize=(8, 3.2), layout="constrained")
    for position, estimate in enumerate(estimates):
        effect = estimate["effect_pp"]
        interval = [[effect - estimate["ci_low_pp"]], [estimate["ci_high_pp"] - effect]]
        color = ARM_COLORS[1] if position == 0 else ARM_COLORS[0]
        axis.errorbar(effect, position, xerr=interval, color=color, fmt="o", capsize=4, linewidth=2)
    axis.set_yticks(range(len(estimates)), [estimate["model"] for estimate in estimates])
    axis.invert_yaxis()
    axis.axvline(0, color="#637381", linewidth=1)
    axis.set_xlabel("Change in the probability that both voted (percentage points)")
    axis.set_title("Neighbors compared with Self", loc="left", weight="bold", pad=15)
    axis.spines[["top", "right", "left"]].set_visible(False)
    axis.tick_params(axis="y", length=0)
    fig.savefig(RESULTS / "effect_estimates.png", dpi=200)
    plt.close(fig)


def run() -> None:
    sample, main = load_sample()
    outcome = "both_voted_2006"
    primary = blocked_ols(main, outcome, "Block fixed effects")
    estimates = [
        primary,
        blocked_ols(main, outcome, "Add prior turnout", ("votes_2004",)),
        unadjusted_ols(sample, outcome, "Unadjusted, all eligible"),
    ]
    balance = blocked_ols(main.assign(prior_share=main["votes_2004"] / 2), "prior_share", "August 2004 turnout")
    randomization = randomization_check(main, primary["effect_pp"] / 100)
    summary = outcome_summary(main)

    RESULTS.mkdir(exist_ok=True)
    pd.DataFrame(estimates).to_csv(RESULTS / "estimates.csv", index=False, float_format="%.8g")
    summary.to_csv(RESULTS / "turnout_by_letter.csv", index=False, float_format="%.8g")
    report = {"primary": primary, "prior_turnout_check": balance, "randomization_check": randomization}
    (RESULTS / "inference.json").write_text(json.dumps(report, indent=2) + "\n")
    plot_turnout(summary)
    plot_effects(estimates)
    print(f"Neighbors vs Self: {primary['effect_pp']:+.2f} pp "
          f"(95% CI {primary['ci_low_pp']:+.2f} to {primary['ci_high_pp']:+.2f}, "
          f"p = {primary['p_value']:.3g}).")


if __name__ == "__main__":
    run()
