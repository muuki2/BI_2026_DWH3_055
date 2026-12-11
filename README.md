# Online News Popularity Prediction — 188.429 BI WS2026, Assignment 3 (Group 055)

Predicting the number of social-media shares of Mashable news articles before
publication, following CRISP-DM with full PROV-O provenance via the extended
Tool4Boxology (T4B).

- **Dataset**: [Online News Popularity (UCI #332)](https://archive.ics.uci.edu/dataset/332/online+news+popularity),
  39,644 articles × 61 attributes, CC BY 4.0.
  Citation: K. Fernandes, P. Vinagre, P. Cortez — *A Proactive Intelligent
  Decision Support System for Predicting the Popularity of Online News*, EPIA 2015.
- **Student A**: Murat Kolic (12551216) — setup, T4B pipeline &
  provenance, Section 2 technical exploration, Section 4 modeling.
- **Student B**: Julia Bogdani (12402398) — Sections 1 & 3, data
  registration, interpretation, Section 5 evaluation, report.

## Repository layout

```
online_news_popularity_prediction_crispdm/
                              the T4B notebook, its project model (.ttl) and provenance/<run id>/
Diagram_2026-12-09.boxology   the T4B drawing itself (open it at t4b.komunitech.id)
docs/t4b_pipeline_design.md   specification of the drawing: boxes, objectives, criteria, metrics
src/download_data.py          fetch + checksum-verify the dataset into data/raw/
src/section2_exploration.py   Section 2: statistics, quality checks, correlations, figures
src/t4b_code_blocks/          code to paste into the generated notebook's YOUR CODE blocks
report/figures|tables/        generated figures and tables for the (interim) report
report/section2_findings.md   generated findings summary (input for Sections 2e-2g, 3)
BI_house_price_*_061226/      course worked example from the T4B manual (reference only,
                              not part of the submission archive)
```

## Setup

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python src/download_data.py
.venv/bin/python src/section2_exploration.py
```

## Workflow (provenance-first)

1. Draw the pipeline in [T4B](https://t4b.komunitech.id/) exactly as specified
   in `docs/t4b_pipeline_design.md`; enter both students in the download form.
2. Export the notebook into this repository; paste the blocks from
   `src/t4b_code_blocks/` into the matching `YOUR CODE` sections.
3. Run cells in Jupyter — every run writes PROV-O traces to `provenance/<run id>/`
   and sends them to the course triplestore; the repo's git commit is recorded
   because the notebook folder lives inside this repository.
4. Interim submission (11.12.2026): Sections 1–3. Final (11.1.2027): full report,
   notebook, `.boxology` drawing, `provenance/`, as
   `BI2026_gr055_12551216_12402398.zip` (exactly this name, with a single
   `.zip` extension); the report inside it as `BI2026_gr055_12551216_12402398.pdf`.

## Licenses

Code: MIT (see `LICENSE`). Report text and figures: CC BY 4.0.
Dataset: CC BY 4.0, © original authors (not redistributed here; fetched from UCI).
