"""Section 2 (Data Understanding): technical exploration of Online News Popularity.

Student A deliverable: descriptive statistics, data-quality checks,
correlation analysis and visualizations. Writes tables to report/tables/,
figures to report/figures/ and a findings summary to report/section2_findings.md
(the numbers Student B interprets for items 2e-2g).

The code here is organized to match the T4B boxes (Data Ingestion,
Data Exploration), so each block can be pasted into the corresponding
YOUR CODE block of the generated notebook - see src/t4b_code_blocks/.

Run:  .venv/bin/python src/section2_exploration.py
"""

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "data" / "raw" / "OnlineNewsPopularity" / "OnlineNewsPopularity.csv"
TABLES = ROOT / "report" / "tables"
FIGURES = ROOT / "report" / "figures"
TABLES.mkdir(parents=True, exist_ok=True)
FIGURES.mkdir(parents=True, exist_ok=True)

# ----------------------------------------------------------------------
# Chart style: reference palette (dataviz method) - light mode
# ----------------------------------------------------------------------
BLUE = "#257de0"          # categorical slot 1 - the single series hue
BLUE_DARK = "#1b64be"
INK = "#191919"           # primary ink
INK2 = "#666666"          # secondary ink (axis ticks, titles)
GRID = "#e7e7e7"          # hairline gridline
BASE = "#c2c2c2"          # baseline / axis
SEQ_BLUES = ["#cce3fd", "#9dc8f7", "#6aabf1", "#519ced", "#338ced",
             "#2370cd", "#1b64be", "#0f4a96", "#0e3d7e"]  # sequential ramp
DIVERGING = ["#0f4a96", "#519ced", "#efefef", "#f0908f", "#c0393a"]  # blue-gray-red

mpl.rcParams.update({
    "figure.dpi": 150, "savefig.dpi": 150, "savefig.bbox": "tight",
    "font.family": "sans-serif", "font.size": 9,
    "text.color": INK, "axes.labelcolor": INK2, "axes.titlecolor": INK,
    "axes.edgecolor": BASE, "axes.linewidth": 0.8,
    "axes.spines.top": False, "axes.spines.right": False,
    "xtick.color": INK2, "ytick.color": INK2,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
    "axes.axisbelow": True,
})

CHANNEL_COLS = {
    "data_channel_is_lifestyle": "Lifestyle",
    "data_channel_is_entertainment": "Entertainment",
    "data_channel_is_bus": "Business",
    "data_channel_is_socmed": "Social Media",
    "data_channel_is_tech": "Tech",
    "data_channel_is_world": "World",
}
WEEKDAY_COLS = {
    "weekday_is_monday": "Mon", "weekday_is_tuesday": "Tue",
    "weekday_is_wednesday": "Wed", "weekday_is_thursday": "Thu",
    "weekday_is_friday": "Fri", "weekday_is_saturday": "Sat",
    "weekday_is_sunday": "Sun",
}


# ======================================================================
# 01 Data Ingestion (T4B box: dataIngestion)
# ======================================================================
def ingest() -> pd.DataFrame:
    df = pd.read_csv(CSV_PATH)
    # The raw CSV has a leading space in every header except 'url'
    df.columns = [c.strip() for c in df.columns]
    print(f"Ingested {df.shape[0]} rows x {df.shape[1]} columns from {CSV_PATH.name}")
    return df


# ======================================================================
# 02 Data Exploration (T4B box: dataExploration)
# ======================================================================
def descriptive_statistics(df: pd.DataFrame) -> pd.DataFrame:
    num = df.drop(columns=["url"])
    stats = pd.DataFrame({
        "count": num.count(),
        "missing": num.isna().sum(),
        "distinct": num.nunique(),
        "min": num.min(),
        "q25": num.quantile(0.25),
        "median": num.median(),
        "q75": num.quantile(0.75),
        "max": num.max(),
        "mean": num.mean(),
        "std": num.std(),
        "skewness": num.skew(),
    }).round(4)
    stats.index.name = "attribute"
    stats.to_csv(TABLES / "descriptive_stats_full.csv")

    key_attrs = ["shares", "n_tokens_title", "n_tokens_content", "n_unique_tokens",
                 "n_non_stop_words", "num_hrefs", "num_imgs", "num_videos",
                 "average_token_length", "num_keywords", "kw_avg_avg",
                 "self_reference_avg_sharess", "is_weekend",
                 "global_subjectivity", "global_sentiment_polarity", "title_subjectivity"]
    stats.loc[key_attrs].to_csv(TABLES / "descriptive_stats_key.csv")
    return stats


def data_quality_checks(df: pd.DataFrame) -> pd.DataFrame:
    shares = df["shares"]
    n = len(df)
    broken = df[df["n_unique_tokens"] > 1]  # rates > 1 are impossible
    zero_content = df[df["n_tokens_content"] == 0]
    no_channel = df[df[list(CHANNEL_COLS)].sum(axis=1) == 0]
    kw_sentinel = df[(df["kw_min_min"] < 0) | (df["kw_avg_min"] < 0) | (df["kw_min_avg"] < 0)]
    checks = pd.DataFrame([
        ("duplicate URLs", df["url"].duplicated().sum(), "rows sharing a URL (0 = each article once)"),
        ("duplicate feature rows", df.drop(columns='url').duplicated().sum(),
         "identical rows ignoring the URL"),
        ("missing values", int(df.isna().sum().sum()), "dataset is fully populated"),
        ("impossible token rates", len(broken),
         "n_unique_tokens/n_non_stop_words are rates but exceed 1 (known corrupt row, "
         f"max n_unique_tokens = {df['n_unique_tokens'].max():.0f})"),
        ("zero-content articles", len(zero_content),
         f"n_tokens_content = 0 ({len(zero_content)/n:.1%}); text features of these rows are all 0"),
        ("articles without channel", len(no_channel),
         f"all six data_channel_is_* are 0 ({len(no_channel)/n:.1%}); channel is incomplete, not binary-clean"),
        ("negative keyword shares", len(kw_sentinel),
         "kw_*_min/kw_min_avg contain -1 used as a missing-value sentinel, not a real share count"),
        ("extreme target outliers", int((shares > shares.quantile(0.99)).sum()),
         f"shares above the 99th percentile ({shares.quantile(0.99):.0f}); max = {shares.max():,.0f}"),
        ("timedelta censoring", int((df['timedelta'] < 30).sum()),
         "articles crawled <30 days after publication had less time to accumulate shares"),
    ], columns=["check", "n_rows", "note"])
    checks.to_csv(TABLES / "data_quality_checks.csv", index=False)
    return checks


def group_distributions(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    def add(group: str, name: str, mask: pd.Series):
        s = df.loc[mask, "shares"]
        rows.append({
            "grouping": group, "group": name, "n": int(mask.sum()),
            "share_of_rows": round(mask.mean(), 4),
            "median_shares": s.median(), "mean_shares": round(s.mean(), 1),
            "pct_popular_ge_1400": round((s >= 1400).mean(), 4),
        })
    for col, name in CHANNEL_COLS.items():
        add("channel", name, df[col] == 1)
    add("channel", "Other/none", df[list(CHANNEL_COLS)].sum(axis=1) == 0)
    for col, name in WEEKDAY_COLS.items():
        add("weekday", name, df[col] == 1)
    add("weekend", "Weekend", df["is_weekend"] == 1)
    add("weekend", "Weekday", df["is_weekend"] == 0)
    out = pd.DataFrame(rows)
    out.to_csv(TABLES / "group_distributions.csv", index=False)
    return out


def correlation_analysis(df: pd.DataFrame):
    num = df.drop(columns=["url", "timedelta"])
    log_shares = np.log10(num["shares"])
    feats = num.drop(columns=["shares"])
    pearson_log = feats.corrwith(log_shares, method="pearson")
    spearman = feats.corrwith(num["shares"], method="spearman")
    corr = pd.DataFrame({
        "spearman_with_shares": spearman.round(4),
        "pearson_with_log10_shares": pearson_log.round(4),
    })
    corr["abs_spearman"] = corr["spearman_with_shares"].abs()
    corr = corr.sort_values("abs_spearman", ascending=False).drop(columns="abs_spearman")
    corr.index.name = "attribute"
    corr.head(20).to_csv(TABLES / "correlations_with_target.csv")

    top15 = corr.head(15).index.tolist()
    mat = num[top15 + ["shares"]].corr(method="spearman")
    return corr, mat


# ----------------------------------------------------------------------
# Figures
# ----------------------------------------------------------------------
def fig01_target_distribution(df: pd.DataFrame):
    shares = df["shares"]
    fig, axes = plt.subplots(1, 2, figsize=(8.4, 3.0))
    ax = axes[0]
    cut = 10000
    shown = shares[shares <= cut]
    ax.hist(shown, bins=60, color=BLUE, edgecolor="white", linewidth=0.3)
    ax.set_title(f"Shares ≤ {cut:,} ({len(shown)/len(shares):.1%} of articles; "
                 "tail not shown)", fontsize=9, loc="left")
    ax.set_xlabel("shares")
    ax.set_ylabel("articles")
    ax = axes[1]
    ax.hist(np.log10(shares), bins=60, color=BLUE, edgecolor="white", linewidth=0.3)
    for q, lbl in [(shares.median(), f"median = {shares.median():.0f}")]:
        ax.axvline(np.log10(q), color=INK, linewidth=1, linestyle="--")
        ax.text(np.log10(q) + 0.05, ax.get_ylim()[1] * 0.92, lbl, color=INK, fontsize=8)
    ax.set_title("log10(shares)", fontsize=9, loc="left")
    ax.set_xlabel("log10(shares)")
    fig.suptitle("Distribution of the target attribute 'shares' (n = 39,644)",
                 x=0.01, ha="left", fontsize=10, fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(FIGURES / "fig01_target_distribution.png")
    plt.close(fig)


def _group_box(df, groups, title, fname, order=None):
    """Horizontal boxplots of log10(shares) per group, one hue, counts annotated."""
    data, labels, ns = [], [], []
    for name, mask in groups.items():
        data.append(np.log10(df.loc[mask, "shares"]))
        labels.append(name)
        ns.append(int(mask.sum()))
    if order:
        idx = [labels.index(o) for o in order]
        data = [data[i] for i in idx]; ns = [ns[i] for i in idx]; labels = order
    fig, ax = plt.subplots(figsize=(7.2, 0.42 * len(labels) + 1.4))
    bp = ax.boxplot(data, vert=False, showfliers=False, patch_artist=True, widths=0.55,
                    medianprops=dict(color="white", linewidth=1.2),
                    boxprops=dict(facecolor=BLUE, edgecolor="none"),
                    whiskerprops=dict(color=BASE), capprops=dict(color=BASE))
    ax.set_yticks(range(1, len(labels) + 1))
    ax.set_yticklabels([f"{l}  (n={n:,})" for l, n in zip(labels, ns)])
    ax.invert_yaxis()
    for i, d in enumerate(data):
        med = np.median(d)
        ax.annotate(f"{10**med:,.0f}", xy=(med, i + 1), xytext=(0, 11),
                    textcoords="offset points", ha="center", fontsize=7.5, color=INK)
    ax.set_xlabel("log10(shares) - box = IQR, white line/label = median shares")
    ax.set_title(title, loc="left", fontsize=10, fontweight="bold")
    fig.savefig(FIGURES / fname)
    plt.close(fig)


def fig02_channel(df):
    groups = {name: df[col] == 1 for col, name in CHANNEL_COLS.items()}
    groups["Other/none"] = df[list(CHANNEL_COLS)].sum(axis=1) == 0
    order = [k for k, _ in sorted(groups.items(),
             key=lambda kv: -df.loc[kv[1], "shares"].median())]
    _group_box(df, groups, "Shares by data channel", "fig02_shares_by_channel.png", order)


def fig03_weekday(df):
    groups = {name: df[col] == 1 for col, name in WEEKDAY_COLS.items()}
    _group_box(df, groups, "Shares by publication weekday",
               "fig03_shares_by_weekday.png", list(WEEKDAY_COLS.values()))


def fig04_heatmap(mat: pd.DataFrame):
    cmap = mpl.colors.LinearSegmentedColormap.from_list("div", DIVERGING)
    n = len(mat)
    fig, ax = plt.subplots(figsize=(7.6, 6.6))
    im = ax.imshow(mat.values, cmap=cmap, vmin=-1, vmax=1)
    ax.set_xticks(range(n)); ax.set_yticks(range(n))
    ax.set_xticklabels(mat.columns, rotation=45, ha="right", fontsize=7)
    ax.set_yticklabels(mat.columns, fontsize=7)
    ax.grid(False)
    for i in range(n):
        for j in range(n):
            v = mat.values[i, j]
            ax.text(j, i, f"{v:.2f}".replace("0.", "."), ha="center", va="center",
                    fontsize=5.6, color="white" if abs(v) > 0.55 else INK)
    cbar = fig.colorbar(im, ax=ax, shrink=0.75)
    cbar.set_label("Spearman rank correlation", color=INK2, fontsize=8)
    cbar.outline.set_visible(False)
    ax.set_title("Spearman correlations: 15 attributes most associated with shares",
                 loc="left", fontsize=10, fontweight="bold")
    fig.savefig(FIGURES / "fig04_correlation_heatmap.png")
    plt.close(fig)


def fig05_top_predictors(df):
    cmap = mpl.colors.LinearSegmentedColormap.from_list("seq", SEQ_BLUES)
    pairs = [("kw_avg_avg", "avg. shares of the article's keywords"),
             ("self_reference_avg_sharess", "avg. shares of linked Mashable articles")]
    fig, axes = plt.subplots(1, 2, figsize=(8.4, 3.4), sharey=True)
    for ax, (col, lbl) in zip(axes, pairs):
        x = df[col].clip(lower=1)  # zeros are drawn at 10^0; see caption
        hb = ax.hexbin(np.log10(x), np.log10(df["shares"]), gridsize=45,
                       cmap=cmap, mincnt=1, linewidths=0)
        ax.set_xlabel(f"log10({col})\n{lbl}")
    axes[0].set_ylabel("log10(shares)")
    cbar = fig.colorbar(hb, ax=axes, shrink=0.85)
    cbar.set_label("articles per bin", color=INK2, fontsize=8)
    cbar.outline.set_visible(False)
    fig.suptitle("Strongest individual predictors vs. shares (log-log)",
                 x=0.01, ha="left", fontsize=10, fontweight="bold")
    fig.savefig(FIGURES / "fig05_top_predictors_hexbin.png")
    plt.close(fig)


def fig06_feature_distributions(df):
    cols = ["n_tokens_title", "n_tokens_content", "num_hrefs", "num_imgs",
            "num_videos", "average_token_length", "global_subjectivity",
            "global_sentiment_polarity"]
    clip = {"n_tokens_content": 2500, "num_hrefs": 60, "num_imgs": 30, "num_videos": 10}
    fig, axes = plt.subplots(2, 4, figsize=(9.6, 4.2))
    for ax, col in zip(axes.ravel(), cols):
        if col in clip:
            x = df.loc[df[col] <= clip[col], col]
            ttl = f"{col}\n(≤{clip[col]}; {1 - len(x)/len(df):.1%} above not shown)"
        else:
            x, ttl = df[col], col
        ax.hist(x, bins=40, color=BLUE, edgecolor="white", linewidth=0.2)
        ax.set_title(ttl, fontsize=7.2, loc="left")
        ax.tick_params(labelsize=6.5)
    fig.suptitle("Distributions of key content attributes", x=0.01, ha="left",
                 fontsize=10, fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(FIGURES / "fig06_feature_distributions.png")
    plt.close(fig)


# ----------------------------------------------------------------------
def write_findings(df, stats, checks, groups, corr):
    shares = df["shares"]
    top = corr.head(10)
    lines = [
        "# Section 2 - technical findings (auto-generated by src/section2_exploration.py)",
        "",
        "Numbers below feed items 2a-2d (A) and give Student B the raw material for 2e-2g.",
        "",
        "## Target",
        f"- shares: min {shares.min():,.0f}, median {shares.median():,.0f}, "
        f"mean {shares.mean():,.1f}, max {shares.max():,.0f}, skewness {shares.skew():.1f} "
        "- extremely right-skewed; log scale is the natural working scale.",
        f"- {(shares >= 1400).mean():.1%} of articles reach >= 1400 shares "
        "(the 'popular' threshold used by Fernandes et al. 2015).",
        "",
        "## Data quality (see tables/data_quality_checks.csv)",
    ]
    for _, r in checks.iterrows():
        lines.append(f"- {r['check']}: {r['n_rows']:,} rows - {r['note']}")
    lines += [
        "",
        "## Group structure (bias-relevant, tables/group_distributions.csv)",
    ]
    ch = groups[groups.grouping == "channel"].sort_values("n", ascending=False)
    for _, r in ch.iterrows():
        lines.append(f"- {r['group']}: n={r['n']:,} ({r['share_of_rows']:.1%}), "
                     f"median shares {r['median_shares']:,.0f}, "
                     f"popular {r['pct_popular_ge_1400']:.1%}")
    wk = groups[groups.grouping == "weekend"]
    for _, r in wk.iterrows():
        lines.append(f"- {r['group']}: n={r['n']:,}, median shares {r['median_shares']:,.0f}, "
                     f"popular {r['pct_popular_ge_1400']:.1%}")
    lines += [
        "",
        "## Correlations (tables/correlations_with_target.csv)",
        "- No single attribute is strongly correlated with shares; the task is hard "
        "and signal is spread over many weak predictors.",
        "- Top 10 by |Spearman| with shares:",
    ]
    for attr, r in top.iterrows():
        lines.append(f"  - {attr}: Spearman {r['spearman_with_shares']:+.3f}, "
                     f"Pearson(log10 shares) {r['pearson_with_log10_shares']:+.3f}")
    lines += [
        "",
        "## Figures",
        "- fig01 target distribution (raw + log10) - heavy tail, median 1,400",
        "- fig02 shares by channel - group sizes and medians differ (bias input for 2e/2f)",
        "- fig03 shares by weekday - weekend articles have higher median shares",
        "- fig04 Spearman heatmap of top-15 attributes - keyword/self-reference blocks correlate internally",
        "- fig05 hexbin of the two strongest predictors vs shares",
        "- fig06 distributions of key content attributes - counts are right-skewed, NLP scores are bounded",
    ]
    (ROOT / "report" / "section2_findings.md").write_text("\n".join(lines))


def main():
    df = ingest()
    stats = descriptive_statistics(df)
    checks = data_quality_checks(df)
    groups = group_distributions(df)
    corr, mat = correlation_analysis(df)
    fig01_target_distribution(df)
    fig02_channel(df)
    fig03_weekday(df)
    fig04_heatmap(mat)
    fig05_top_predictors(df)
    fig06_feature_distributions(df)
    write_findings(df, stats, checks, groups, corr)
    print("\nTables  ->", TABLES)
    print("Figures ->", FIGURES)
    print("Summary ->", ROOT / "report" / "section2_findings.md")


if __name__ == "__main__":
    main()
