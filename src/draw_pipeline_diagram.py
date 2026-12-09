"""Render docs/pipeline_diagram.png: the T4B pipeline drawing as an image.

Mirrors the Boxology conventions of docs/t4b_pipeline_design.md section 3:
rounded blue ellipses = Data boxes, beige hexagon = Model box, white
rectangles = process boxes, horizontal bands = CRISP-DM phases.

Run:  .venv/bin/python src/draw_pipeline_diagram.py
"""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyBboxPatch, Polygon

OUT = Path(__file__).resolve().parent.parent / "docs" / "pipeline_diagram.png"

INK, INK2, BASE = "#191919", "#666666", "#c2c2c2"
DATA_FILL, DATA_EDGE = "#cce3fd", "#1b64be"
MODEL_FILL, MODEL_EDGE = "#f2e4c9", "#8a6d1a"
PROC_FILL, PROC_EDGE = "#ffffff", "#666666"
BAND_FILL = "#f4f6f8"

fig, ax = plt.subplots(figsize=(13.2, 7.2), dpi=150)
ax.set_xlim(-10.5, 101.5)
ax.set_ylim(0, 100)
ax.axis("off")

# CRISP-DM phase bands (ymin, ymax, label)
BANDS = [
    (80, 100, "Data\nUnderstanding"),
    (56, 80, "Data\nPreparation"),
    (38, 56, "Modeling"),
    (20, 38, "Evaluation"),
    (0, 20, "Deployment"),
]
for i, (y0, y1, label) in enumerate(BANDS):
    if i % 2 == 0:
        ax.add_patch(plt.Rectangle((-10.5, y0), 112, y1 - y0, facecolor=BAND_FILL,
                                   edgecolor="none", zorder=0))
    ax.axhline(y1, color=BASE, linewidth=0.6, zorder=1)
    ax.text(-9.8, (y0 + y1) / 2, label, ha="left", va="center",
            fontsize=7.5, color=INK2, style="italic", zorder=3)

NODES = {}  # name -> (x, y, semi_x, semi_y) for edge-anchored arrows


def label(x, y, name, typ):
    ax.text(x, y + 1.0, name, ha="center", va="center", fontsize=8.3,
            color=INK, fontweight="bold", zorder=5)
    ax.text(x, y - 2.1, typ, ha="center", va="center", fontsize=6.8,
            color=INK2, style="italic", zorder=5)


def data_box(x, y, name, typ="beam:Data", w=15.5, h=8.5):
    ax.add_patch(Ellipse((x, y), w, h, facecolor=DATA_FILL,
                         edgecolor=DATA_EDGE, linewidth=1.1, zorder=4))
    label(x, y, name, typ)
    NODES[name] = (x, y, w / 2 + 0.7, h / 2 + 0.7)


def proc_box(x, y, name, typ, w=15.5, h=7.5):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                                boxstyle="round,pad=0.4,rounding_size=0.8",
                                facecolor=PROC_FILL, edgecolor=PROC_EDGE,
                                linewidth=1.1, zorder=4))
    label(x, y, name, typ)
    NODES[name] = (x, y, w / 2 + 1.0, h / 2 + 1.0)


def model_box(x, y, name, typ="beam:Model", w=19, h=8.5):
    pts = [(x - w / 2 + 2.2, y - h / 2), (x + w / 2 - 2.2, y - h / 2),
           (x + w / 2, y), (x + w / 2 - 2.2, y + h / 2),
           (x - w / 2 + 2.2, y + h / 2), (x - w / 2, y)]
    ax.add_patch(Polygon(pts, facecolor=MODEL_FILL, edgecolor=MODEL_EDGE,
                         linewidth=1.1, zorder=4))
    label(x, y, name, typ)
    NODES[name] = (x, y, w / 2 + 0.7, h / 2 + 0.7)


def _edge_point(node, towards):
    """Point on the node's bounding ellipse in the direction of `towards`."""
    x, y, sx, sy = node
    dx, dy = towards[0] - x, towards[1] - y
    t = 1.0 / max(((dx / sx) ** 2 + (dy / sy) ** 2) ** 0.5, 1e-9)
    return (x + dx * t, y + dy * t)


def arrow(a, b, rad=0.0):
    na, nb = NODES[a], NODES[b]
    start = _edge_point(na, nb[:2])
    end = _edge_point(nb, na[:2])
    ax.annotate("", xy=end, xytext=start, zorder=3,
                arrowprops=dict(arrowstyle="-|>", color=INK2, linewidth=1.1,
                                shrinkA=1, shrinkB=1,
                                connectionstyle=f"arc3,rad={rad}",
                                mutation_scale=11))


# --- Data Understanding ------------------------------------------------------
data_box(16, 90, "Online News CSV", "beam:Data, sc:Dataset")
proc_box(34.5, 90, "Data Ingestion", "beam:Process")
data_box(52.5, 90, "Raw Data")
proc_box(74.5, 90, "Data Exploration", "beam:Process")
data_box(92, 90, "Data Profile")

# --- Data Preparation (flow right-to-left) -----------------------------------
proc_box(73, 68, "Data Cleaning", "beam:Transform")
data_box(54, 68, "Clean Data")
proc_box(35, 68, "Feature Engineering", "beam:Engineer")
data_box(14, 70, "Feature Data")
data_box(87.5, 59.5, "Test Data")

# --- Modeling ----------------------------------------------------------------
proc_box(35, 47, "Model Training", "beam:Train")
model_box(60, 47, "Shares Prediction Model")

# --- Evaluation --------------------------------------------------------------
proc_box(60, 29, "Model Evaluation", "beam:Infer")
data_box(82, 29, "Prediction Results")

# --- Deployment --------------------------------------------------------------
proc_box(82, 10, "Results Visualization", "beam:Process (no output)", w=17.5)

# --- Clusters: one per process box (T4B rule: exactly ONE process each) -----
# Optional overlay: we do not use clusters in the T4B drawing; set True only
# if the export ever demands them (membership table in docs/t4b_pipeline_design.md).
DRAW_CLUSTERS = False
CLUSTERS = [
    ("C1", ["Online News CSV", "Data Ingestion", "Raw Data"]),
    ("C2", ["Data Exploration", "Data Profile"]),
    ("C3", ["Data Cleaning", "Clean Data", "Test Data"]),
    ("C4", ["Feature Engineering", "Feature Data"]),
    ("C5", ["Model Training", "Shares Prediction Model"]),
    ("C6", ["Model Evaluation", "Prediction Results"]),
    ("C7", ["Results Visualization"]),
]
for cname, members in (CLUSTERS if DRAW_CLUSTERS else []):
    xs0 = min(NODES[m][0] - NODES[m][2] for m in members)
    xs1 = max(NODES[m][0] + NODES[m][2] for m in members)
    ys0 = min(NODES[m][1] - NODES[m][3] for m in members)
    ys1 = max(NODES[m][1] + NODES[m][3] for m in members)
    pad = 1.0
    ax.add_patch(FancyBboxPatch((xs0 - pad, ys0 - pad),
                                (xs1 - xs0) + 2 * pad, (ys1 - ys0) + 2 * pad,
                                boxstyle="round,pad=0.3,rounding_size=1.2",
                                facecolor="none", edgecolor="#9aa0a8",
                                linewidth=0.9, linestyle=(0, (4, 3)), zorder=1.6))
    ax.text(xs0 - pad + 0.8, ys1 + pad - 0.4, cname, ha="left", va="top",
            fontsize=6.8, color=INK2, fontweight="bold", zorder=5)

# --- Arrows: beam:use into a process, beam:produce out of it -----------------
arrow("Online News CSV", "Data Ingestion")
arrow("Data Ingestion", "Raw Data")
arrow("Raw Data", "Data Exploration")
arrow("Data Exploration", "Data Profile")
arrow("Raw Data", "Data Cleaning", rad=-0.15)
arrow("Data Profile", "Data Cleaning", rad=0.15)
arrow("Data Cleaning", "Clean Data")
arrow("Clean Data", "Feature Engineering")
arrow("Feature Engineering", "Feature Data")
arrow("Data Cleaning", "Test Data", rad=-0.15)
arrow("Feature Data", "Model Training", rad=-0.12)
arrow("Model Training", "Shares Prediction Model")
arrow("Shares Prediction Model", "Model Evaluation")
arrow("Test Data", "Model Evaluation", rad=-0.1)
arrow("Model Evaluation", "Prediction Results")
arrow("Prediction Results", "Results Visualization")

ax.set_title("T4B pipeline: Online News Popularity Prediction (Group 055)",
             loc="left", fontsize=11, fontweight="bold", color=INK)
fig.savefig(OUT, bbox_inches="tight", facecolor="white")
print("wrote", OUT)
