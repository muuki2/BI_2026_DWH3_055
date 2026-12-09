# T4B pipeline design — Online News Popularity (Group 055)

This is the complete specification of the Tool4Boxology drawing for our project.
Draw it at https://t4b.komunitech.id/ exactly as written here, then export the
notebook (Download form settings at the bottom). The paste-ready code for the
generated notebook cells is in `src/t4b_code_blocks/`.

Responsible: Student A (pipeline design, notebook generation, provenance
configuration). Student B registers the dataset in the TUWEL wiki — **do this
first, datasets are first-come-first-serve** (max 2 groups per dataset).

## 1. Scenario (for Business Understanding, Section 1 — Student B refines text)

An online news publisher (Mashable-style) wants a decision-support tool that
estimates how many social-media shares an article will reach **before it is
published**. Editors use the estimate to pick the publication slot (day of
week), decide which articles get promotion, and balance the content mix across
channels. We pose it as a **regression problem**: predict the number of shares
from the 58 content/metadata attributes known at publication time.
(Regression avoids the assignment's ≥4-class rule for classification tasks;
the well-known binary benchmark of Fernandes et al. 2015 — accuracy 0.67,
AUC 0.73 at threshold 1400 — remains our literature anchor for Section 5.)

## 2. Dataset (register in TUWEL + enter in the T4B dataset box / download form)

| Field | Value |
|---|---|
| Name | `Online News Popularity` |
| URL | `https://archive.ics.uci.edu/dataset/332/online+news+popularity` |
| License | `https://creativecommons.org/licenses/by/4.0/` (CC BY 4.0) |
| Description | Statistics of 39,644 Mashable.com articles published Jan 2013–Jan 2015 with their number of social shares; 61 attributes (58 predictive, url + timedelta non-predictive, target = shares); no missing values. Fernandes, Vinagre & Cortez, EPIA 2015. |
| File | `OnlineNewsPopularity.csv` (24.3 MB), SHA-256 `b66d9088632308cc27fa35af847650d174a5a50503987c4e511de94a99d1c218` |

## 3. The drawing: boxes and arrows

Overview of the drawing (rounded = Data boxes, hexagon = Model box,
rectangles = process boxes; arrows are `beam:use` into a process and
`beam:produce` out of it). Renders in VS Code preview / GitLab / GitHub:

```mermaid
flowchart LR
    subgraph DU["Data Understanding"]
        CSV(["Online News CSV<br/><i>sc:Dataset</i>"]) --> ING["Data Ingestion<br/><i>beam:Process</i>"]
        ING --> RAW(["Raw Data"])
        RAW --> EXP["Data Exploration<br/><i>beam:Process</i>"]
        EXP --> PROF(["Data Profile"])
    end
    subgraph DP["Data Preparation"]
        CLEAN["Data Cleaning<br/><i>beam:Transform</i>"] --> CD(["Clean Data"])
        CD --> FE["Feature Engineering<br/><i>beam:Engineer</i>"]
        FE --> FD(["Feature Data"])
        FE --> TD(["Test Data"])
    end
    RAW --> CLEAN
    PROF --> CLEAN
    subgraph MO["Modeling"]
        TRAIN["Model Training<br/><i>beam:Train</i>"] --> MODEL{{"Shares Prediction Model<br/><i>beam:Model</i>"}}
    end
    FD --> TRAIN
    subgraph EV["Evaluation"]
        EVAL["Model Evaluation<br/><i>beam:Infer</i>"] --> PRED(["Prediction Results"])
    end
    MODEL --> EVAL
    TD --> EVAL
    subgraph DE["Deployment"]
        VIZ["Results Visualization<br/><i>beam:Process</i><br/>(no output)"]
    end
    PRED --> VIZ

    classDef data fill:#cce3fd,stroke:#1b64be,color:#191919
    classDef model fill:#f2e4c9,stroke:#8a6d1a,color:#191919
    classDef proc fill:#ffffff,stroke:#666666,color:#191919
    class CSV,RAW,PROF,CD,FD,TD,PRED data
    class MODEL model
    class ING,EXP,CLEAN,FE,TRAIN,EVAL,VIZ proc
```

Data/Model boxes (ellipses), with the variable name the notebook will derive:

| Box label | Type | Variable |
|---|---|---|
| Online News CSV | Data (the dataset; fill in the dataset fields above) | `online_news_csv` |
| Raw Data | Data | `raw_data` |
| Data Profile | Data | `data_profile` |
| Clean Data | Data | `clean_data` |
| Feature Data | Data | `feature_data` |
| Test Data | Data | `test_data` |
| Shares Prediction Model | Model | `shares_prediction_model` |
| Prediction Results | Data | `prediction_results` |

Process boxes (rectangles) and arrows (`use →` into the box, `produce →` out):

| # | Box label | Type | uses | produces | CRISP-DM phase it lands in |
|---|---|---|---|---|---|
| 1 | Data Ingestion | Process | Online News CSV | Raw Data | Data Understanding |
| 2 | Data Exploration | Process | Raw Data | Data Profile | Data Understanding |
| 3 | Data Cleaning | Transform | Raw Data, Data Profile | Clean Data | Data Preparation |
| 4 | Feature Engineering | Engineer | Clean Data | Feature Data, Test Data | Data Preparation |
| 5 | Model Training | Train | Feature Data | Shares Prediction Model | Modeling |
| 6 | Model Evaluation | Infer | Shares Prediction Model, Test Data | Prediction Results | Evaluation |
| 7 | Results Visualization | Process | Prediction Results | — (no output ⇒ deployment box) | Deployment |

Notes:
- Data Profile flows into Data Cleaning on purpose: the exploration findings
  (broken row, zero-content articles, keyword sentinels) justify the cleaning
  steps, and the arrow makes that machine-readable.
- Feature Engineering produces both Feature Data (train+validation) and Test
  Data, so the test split goes through identical feature transformations.
  The train/validation split itself happens inside Model Training (Section 4c,
  final submission) and will be documented there.

## 4. Objectives, success criteria, metrics (enter in T4B)

### Business objective BO1 — "Increase audience reach of published articles"
Comment: editors place and promote articles using predicted shares.
- Success criterion: **"Average shares per article up 10%"** — measured from
  portal analytics two quarters after adoption (outside the notebook; it stays
  unmeasured in the interim, like the course example's satisfaction survey).
  - Metric: `Average Shares Uplift`, threshold **≥ 10 PERCENT**.

### Technical objective TO1 — "Predict article shares before publication"
Comment: regression on log-transformed shares; contributes to BO1.
- SC1 **"Within factor 2 for at least half of the articles"**
  - Metric: `Share Within Factor 2`, **≥ 50 PERCENT** — share of test articles
    whose prediction lies between 0.5× and 2× the actual shares.
- SC2 **"Clearly better than the mean baseline"**
  - Metric: `R2 On Log Shares`, **≥ 0.10 UNITLESS** — R² on log10(shares),
    test set.
- SC3 **"No systematic over- or under-prediction"**
  - Metric: `Share Of Over Predictions`, **> 40 and < 60 PERCENT**.
- SC4 **"Fast enough for the editorial dashboard"**
  - Metric: `Prediction Time Per Article`, **< 10 MilliSEC** (average).

### Risks (beamr:Risk; AI-risk item 1f)

| Risk | Impact | Likelihood | Success criterion | Metric, threshold |
|---|---|---|---|---|
| Heavy-tailed target distorts training (viral outliers dominate squared losses) | High | High | "Robust on typical articles" | `Median Absolute Percentage Error` **≤ 60 PERCENT** on test data |
| Data quality issues (corrupt token-rate row, 3% zero-content articles, −1 sentinels in keyword attributes, 15.5% of rows without channel) | Medium | High | "Enough plausible rows to trust training" | `Data Quality Score` **≥ 95 PERCENT** — share of rows passing plausibility checks after cleaning |
| Popularity bias: model under-serves small channels (Lifestyle 5.3%, Social Media 5.9%) and reinforces clickbait; channel acts as our protected-attribute analogue (items 2e, 5e) | High | Medium | "Comparable error across channels" | `Channel Error Ratio` **≤ 150 PERCENT** — median absolute log-error of the worst channel ÷ overall, in percent |

Justifications to record with `s.note()` where decisions are taken (thresholds
come from the exploration in `report/section2_findings.md`): median shares
1,400 with skewness 34 ⇒ log scale; constant-median baseline reaches ≈ factor-2
coverage of ~35–40% and R² = 0 ⇒ SC1/SC2 thresholds demand real signal without
being utopian (literature R² on log shares ≈ 0.1–0.2).

## 5. Download form settings

- **Data profile**: tick all of rowCount, missingValues, distinctValues,
  minimum, maximum, mean, median, standardDeviation.
- **Stakeholders**: both students, so `s.associatedWith("res:<given>_<family>")`
  works per cell. Student A = Murat (TODO: full name + matriculation number),
  Student B = (TODO: name + matriculation number). Group number: 055
  (TODO: confirm in TUWEL).
- Project name: `Online News Popularity Prediction` (keep it stable: cell code
  is matched by box name on re-download — "Keep my code").
- After generating: place the folder in this repo (it becomes the notebook
  folder; the notebook records the git commit in its provenance because the
  folder is inside this git repository).

## 6. Who does what with this pipeline (interim)

- Cells `Initial data collection`, `01 Data Ingestion`, `02 Data Exploration`:
  Student A — code ready in `src/t4b_code_blocks/`.
- Cell `03 Data Cleaning` + `04 Feature Engineering` notes on decisions
  (Section 3): Student B, using `report/section2_findings.md` and the
  data-quality table as justification; cleaning code skeleton to be agreed on
  together.
- Interim report Sections 1–3: Student B writes, using `report/figures/*` and
  `report/tables/*` produced by `src/section2_exploration.py`.
