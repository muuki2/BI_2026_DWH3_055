# Paste into: "02 Data Exploration" cell (uses raw_data, produces data_profile),
# between the >>> YOUR CODE >>> markers.
#
# The cell's output variable data_profile is the descriptive-statistics table,
# so the provenance records it as a table (Croissant RecordSet) with the ticked
# profile metrics. Figures are shown inline and saved to figures/ next to the
# notebook for the report. Full version with saved CSV tables:
# src/section2_exploration.py in the repository.

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

FIGURES = Path("figures"); FIGURES.mkdir(exist_ok=True)
BLUE, INK, INK2, GRID, BASE = "#257de0", "#191919", "#666666", "#e7e7e7", "#c2c2c2"
mpl.rcParams.update({
    "figure.dpi": 110, "savefig.dpi": 150, "savefig.bbox": "tight", "font.size": 9,
    "axes.edgecolor": BASE, "axes.spines.top": False, "axes.spines.right": False,
    "xtick.color": INK2, "ytick.color": INK2, "axes.labelcolor": INK2,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
})
CHANNELS = {"data_channel_is_lifestyle": "Lifestyle", "data_channel_is_entertainment":
            "Entertainment", "data_channel_is_bus": "Business", "data_channel_is_socmed":
            "Social Media", "data_channel_is_tech": "Tech", "data_channel_is_world": "World"}
WEEKDAYS = {"weekday_is_monday": "Mon", "weekday_is_tuesday": "Tue", "weekday_is_wednesday":
            "Wed", "weekday_is_thursday": "Thu", "weekday_is_friday": "Fri",
            "weekday_is_saturday": "Sat", "weekday_is_sunday": "Sun"}

num = raw_data.drop(columns=["url"])
shares = num["shares"]
log_shares = np.log10(shares)

# --- 2a/2b descriptive statistics: the cell's output table ------------------
data_profile = pd.DataFrame({
    "count": num.count(), "missing": num.isna().sum(), "distinct": num.nunique(),
    "min": num.min(), "q25": num.quantile(0.25), "median": num.median(),
    "q75": num.quantile(0.75), "max": num.max(), "mean": num.mean(),
    "std": num.std(), "skewness": num.skew(),
}).round(4)
data_profile.index.name = "attribute"
display(data_profile)

# --- 2c data quality checks -------------------------------------------------
no_channel = num[list(CHANNELS)].sum(axis=1) == 0
quality = {
    "duplicate URLs": int(raw_data["url"].duplicated().sum()),
    "missing values": int(num.isna().sum().sum()),
    "impossible token rates (n_unique_tokens > 1)": int((num["n_unique_tokens"] > 1).sum()),
    "zero-content articles (n_tokens_content = 0)": int((num["n_tokens_content"] == 0).sum()),
    "articles without any channel flag": int(no_channel.sum()),
    "rows with -1 sentinel in kw_* attributes": int(((num["kw_min_min"] < 0) |
        (num["kw_avg_min"] < 0) | (num["kw_min_avg"] < 0)).sum()),
    "shares above 99th percentile": int((shares > shares.quantile(0.99)).sum()),
}
print("\n".join(f"{k}: {v:,}" for k, v in quality.items()))

# --- 2b correlation analysis ------------------------------------------------
feats = num.drop(columns=["shares", "timedelta"])
corr = pd.DataFrame({
    "spearman_with_shares": feats.corrwith(shares, method="spearman"),
    "pearson_with_log10_shares": feats.corrwith(log_shares, method="pearson"),
})
corr = corr.loc[corr["spearman_with_shares"].abs().sort_values(ascending=False).index]
display(corr.head(20).round(3))

# --- 2d visual exploration --------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(8.4, 3.0))
shown = shares[shares <= 10000]
axes[0].hist(shown, bins=60, color=BLUE)
axes[0].set_title(f"shares ≤ 10,000 ({len(shown)/len(shares):.1%} of articles)",
                  fontsize=9, loc="left")
axes[0].set_xlabel("shares"); axes[0].set_ylabel("articles")
axes[1].hist(log_shares, bins=60, color=BLUE)
axes[1].axvline(np.log10(shares.median()), color=INK, ls="--", lw=1)
axes[1].set_title(f"log10(shares), median = {shares.median():.0f}", fontsize=9, loc="left")
axes[1].set_xlabel("log10(shares)")
fig.suptitle("Target distribution", x=0.01, ha="left", fontweight="bold")
fig.tight_layout(rect=(0, 0, 1, 0.93)); fig.savefig(FIGURES / "fig01_target.png"); plt.show()

def group_box(groups, title, fname, order=None):
    labels = order or list(groups)
    data = [log_shares[groups[l]] for l in labels]
    fig, ax = plt.subplots(figsize=(7.2, 0.42 * len(labels) + 1.4))
    ax.boxplot(data, vert=False, showfliers=False, patch_artist=True, widths=0.55,
               medianprops=dict(color="white", lw=1.2),
               boxprops=dict(facecolor=BLUE, edgecolor="none"),
               whiskerprops=dict(color=BASE), capprops=dict(color=BASE))
    ax.set_yticks(range(1, len(labels) + 1))
    ax.set_yticklabels([f"{l}  (n={int(groups[l].sum()):,})" for l in labels])
    ax.invert_yaxis()
    for i, d in enumerate(data):
        ax.annotate(f"{10**np.median(d):,.0f}", xy=(np.median(d), i + 1), xytext=(0, 11),
                    textcoords="offset points", ha="center", fontsize=7.5, color=INK)
    ax.set_xlabel("log10(shares) - box = IQR, label = median shares")
    ax.set_title(title, loc="left", fontweight="bold")
    fig.savefig(FIGURES / fname); plt.show()

ch_groups = {name: num[col] == 1 for col, name in CHANNELS.items()}
ch_groups["Other/none"] = no_channel
group_box(ch_groups, "Shares by data channel", "fig02_channel.png",
          sorted(ch_groups, key=lambda k: -log_shares[ch_groups[k]].median()))
group_box({name: num[col] == 1 for col, name in WEEKDAYS.items()},
          "Shares by publication weekday", "fig03_weekday.png", list(WEEKDAYS.values()))

top15 = corr.head(15).index.tolist()
mat = num[top15 + ["shares"]].corr(method="spearman")
cmap = mpl.colors.LinearSegmentedColormap.from_list(
    "div", ["#0f4a96", "#519ced", "#efefef", "#f0908f", "#c0393a"])
fig, ax = plt.subplots(figsize=(7.6, 6.6))
im = ax.imshow(mat.values, cmap=cmap, vmin=-1, vmax=1)
ax.set_xticks(range(len(mat))); ax.set_yticks(range(len(mat)))
ax.set_xticklabels(mat.columns, rotation=45, ha="right", fontsize=7)
ax.set_yticklabels(mat.columns, fontsize=7); ax.grid(False)
for i in range(len(mat)):
    for j in range(len(mat)):
        v = mat.values[i, j]
        ax.text(j, i, f"{v:.2f}".replace("0.", "."), ha="center", va="center",
                fontsize=5.6, color="white" if abs(v) > 0.55 else INK)
fig.colorbar(im, ax=ax, shrink=0.75).set_label("Spearman", color=INK2)
ax.set_title("Spearman correlations, top-15 attributes vs shares",
             loc="left", fontweight="bold")
fig.savefig(FIGURES / "fig04_heatmap.png"); plt.show()

# --- provenance notes: what the numbers mean (2a-2d interpretations) --------
s.note("Target shares is extremely right-skewed (median 1,400, mean 3,395, max "
       "843,300, skewness 34): modeling and error metrics work on log10(shares); "
       "53.4% of articles reach the literature popularity threshold of 1,400.")
s.note("Data quality: no missing values and no duplicate URLs, but 1 corrupt row "
       "(token rates > 1, n_unique_tokens = 701), 1,181 zero-content articles "
       "(3.0%) whose text statistics are all zero, 6,134 articles (15.5%) with "
       "no channel flag, and -1 used as a missing-value sentinel in the kw_* "
       "attributes (22,980 rows). These findings flow into Data Cleaning via "
       "the Data Profile box.")
s.note("No strong single predictor: best |Spearman| with shares is kw_avg_avg "
       "at +0.26, then kw_max_avg +0.22 and self_reference_avg_sharess +0.19; "
       "channel and weekend membership also matter (World -0.17, is_weekend "
       "+0.15). Signal is spread over many weak attributes, so the task is "
       "genuinely hard and multivariate models are required.")
s.note("Group structure relevant for bias (items 2e/2f): Lifestyle (5.3%) and "
       "Social Media (5.9%) are small minorities; median shares range from "
       "1,100 (World) to 2,100 (Social Media); weekend articles have median "
       "1,900 vs 1,400 on weekdays. Channel is our protected-attribute "
       "analogue for the Section 5 bias evaluation.")
s.associatedWith("res:student_a")
# REPOSITORY and CODE_LICENSE are set in the YOUR CODE block of the Project setup cell.
s.add("sc:codeRepository", REPOSITORY)
s.add("sc:license", CODE_LICENSE)
s.note("This step is CRISP-DM data understanding (report Section 2). T4B derived the "
       "data preparation phase for it because the box reads Raw Data instead of the "
       "dataset file; runs recorded up to the interim submission (2026-12-11) carry "
       "that label, later runs carry data understanding.")
