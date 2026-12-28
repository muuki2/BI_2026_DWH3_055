# Group 055 • Evidence for sections 2a, 3 and 5b

## What is available when an editor scores a draft?

The proposed decision time is after the text, media, links, metadata and publication slot are provisionally fixed, before publication or promotion. Recompute text measures from that version. Replace actual publication weekday with the scheduled weekday in production. If the channel or slot is unavailable, withhold the prediction until available or validate a reduced model. No post-publication revisions, actual exposure or future popularity may enter X.

The [UCI catalogue, dataset 332](https://archive.ics.uci.edu/dataset/332/online+news+popularity) and its OnlineNewsPopularity.names file describe five topic affinities. The release provides aggregate columns and URLs, without a versioned vocabulary, topic model, training dates or the underlying article text. The [dataset DOI](https://doi.org/10.24432/C5NS3V) identifies Fernandes, Vinagre, Cortez and Sernadela (2015), CC BY 4.0. The legacy names file lists 39,797 instances. Our previous checksum-verified CSV run found 39,644 rows. The authors' evaluation used a filtered 39,000. Use actual run counts and distinguish these populations.

### LDA evidence and decision

Fernandes, Vinagre and Cortez (2015), [EPIA paper](https://doi.org/10.1007/978-3-319-23485-4_53), [full text, section 2.1, page 4](https://files.core.ac.uk/download/pdf/55638607.pdf#page=4), describe deriving five topics across the Mashable texts, followed by scoring article proximity. The authors consider the text available in advance. Their rolling classifier evaluation in section 3.1 does not establish a separate past-only vocabulary and topic fit for each training window.

A draft can exist before publication while the topic basis includes later articles. This would leak distributional information without directly using the target. The description raises a temporal risk. It does not prove that every released score uses future data. Exclude LDA_00 through LDA_04 in the primary specification. Keep them in the table for reproducibility. No topic names are inferred from index numbers. To reconsider them, obtain dated source text and extraction rights, fit tokenization, vocabulary and topics on the training period alone, freeze the transformations, then infer later documents without updating them. A sensitivity run on the supplied columns cannot demonstrate historical availability.

The paper describes keyword rankings and linked-article popularity as historical. Without the underlying timestamped share snapshots we cannot independently reconstruct those inputs. Exclude nine keyword statistics, ten associated indicators and three self-reference statistics. The number of assigned keywords and the number of internal links are distinct count features. Neither is a historical share count.

### Field dictionary and compatibility

[attributes.csv](../online_news_popularity_prediction_crispdm/attributes.csv) is the notebook's machine-readable dictionary. It gives logical types independently of pandas storage, since the CSV stores many counts as floats. The T4B recorder captures observed storage types. Names follow the actual header including self_reference_avg_sharess. The ordering of keyword statistics follows the UCI attribute descriptions. The no-channel indicator denotes an unassigned published flag, not a known seventh category. Unitless text metrics inherit the original tokenizer and sentiment conventions. The interpretation of absolute title subjectivity as distance from 0.5 follows the authors' feature table and is not an independently reconstructed upstream formula.

| Stage | Count | Accounting |
|---|---:|---|
| Raw | 61 | 58 candidate attributes, URL, age and outcome |
| Clean | 70 | Remove URL and age. Add 10 keyword flags and one channel flag |
| Engineered | 77 | Add six deterministic predictors and log10 outcome |
| Primary X | 48 | Exclude two outcomes, 22 popularity-related fields and five topic fields |
| Dictionary union | 79 | All 61 originals and 18 additions |

Development day keys belong to split metadata. Model outputs, latency and score columns are evaluation artifacts. The drawing continues to use the same Feature Data entity. Its ordered predictor list is logged by Feature Engineering. No T4B card or threshold changes are needed. The notebook annotates original and engineered Croissant fields, records the dictionary hash, and stores benchmark information separately from the group's own measurements.

## Regression evidence

**Wang, Li and Zhu (2023).** [Applied Sciences 13(14), 8438](https://doi.org/10.3390/app13148438), sections 4.1 and 4.4, Figure 6 and Table 4. This peer-reviewed comparison uses a random 70/30 training and validation partition. It compares NOTEARS-based selection (FSNT), random forest and boosting selectors and a chi-square approach across regressors including linear regression, elastic net, forests and support vector machines. Figure 6 summarizes MAE and RMSE with changing feature counts. The authors describe minima at 18 features for FSNT and RFHFS. On Online News Popularity, Table 4 reports forest RMSE 0.1112 with FSNT and 0.1120 without selection. Linear regression gives 0.1041 and 0.1035 respectively. The apparent benefit depends on the estimator. No verified conversion to raw shares or our log10 scale was established. Do not borrow the feature count, assume matching units or rank our validation results against these values.

**Johnson and Weinberger (2016).** [Stanford CS229 project report](https://cs229.stanford.edu/proj2016/report/JohnsonWeinberger-PredictingNewsSharing-report.pdf), sections 2–3, Table 1. This is academic coursework, not a peer-reviewed journal article. The study removes records with less than 30 days of exposure, uses two thirds for fitting and one third for testing and predicts raw shares. Chronological separation is unclear. The report gives the following test RMSE in shares.

| Method | Test RMSE |
|---|---:|
| Random Gaussian draws matched to training moments | 16,728 |
| Linear regression | 12,704 |
| Principal components regression | 12,725 |
| Forward selection | 12,705 |
| Ridge | 12,703 |
| Lasso | 12,696 |

The [same project's poster](https://cs229.stanford.edu/proj2016/poster/JohnsonWeinberger-PredictingSocialMediaShares-poster.pdf) lists different test RMSE values of 12,254 for linear regression, 12,289 for ridge and 12,265 for lasso. The discrepancy is unresolved. Use the full report as the main source and retain the poster as a version note. Do not count it as an independent replication.

For context, the archived chronological log-mean baseline had RMSE 6,921.45 shares on 5,989 validation articles. Raw units overlap with the Stanford experiment, but periods, inclusion rules, distribution tails and test membership differ. The lower value cannot establish better forecasting. For the final comparison report raw MAE and RMSE alongside log RMSE, R², factor-two coverage and errors by channel on identical cases for every local method.

## Classification evidence only

**Fernandes, Vinagre and Cortez (2015)**, [section 3.1 and Table 4](https://files.core.ac.uk/download/pdf/55638607.pdf#page=7). Popularity means strictly more than 1,400 shares. The authors advance a 10,000-article training window by 1,000 articles 29 times. They pool 29,000 predictions. ROC AUC was 0.73 for random forest, 0.72 for AdaBoost, 0.71 for SVM, 0.67 for nearest neighbors and 0.65 for naive Bayes. Forest accuracy was 0.67 and F1 was 0.69. This is evidence about discrimination at a binary definition of popularity, not count accuracy.

**Johnson and Weinberger (2016)**, [section 4, Table 3](https://cs229.stanford.edu/proj2016/report/JohnsonWeinberger-PredictingNewsSharing-report.pdf#page=4). At the 1,400-share threshold, forest accuracy was 0.66, sensitivity 0.65 and specificity 0.67. Logistic regression attained 0.65 accuracy. Their linear discriminant classifier also uses the abbreviation LDA, unrelated to topic extraction. Neither accuracy nor AUC can be compared numerically with R², MAE or RMSE.

## Decision limits

A fixed observation horizon remains unverified. Even older training labels were recorded at acquisition and may contain shares accrued after the validation period began. A historical split orders publication events, but it cannot recreate labels known on each prediction date. A prospective evaluation should wait for a common follow-up period before admitting labels, keep a lag between cohorts and monitor channel-level errors and editorial exposure. No directly matched external chronological regression benchmark was established.
