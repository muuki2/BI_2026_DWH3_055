# Group 055 | Student B evaluation handoff

Julia Bogdani (12402398) • Murat Kolic (12551216, A) • 11 January 2027

## Reproduction

Audit run `8abefa46e376` uses notebook commit `440745b`. From the repository root, after obtaining the checksum-verified CSV via the notebook, run both checks with assertions enabled.

```sh
python verify_evaluation.py 8abefa46e376
python audit_validation.py 8abefa46e376
```

The second script independently derives the calendar boundaries and recomputes the 24 validation rows. It requires the untracked CSV under the notebook's OnlineNewsPopularity directory. The first script also tests stale state and a synthetic final fit. These checks assume the current baseline protocol and group 055, so extend them for the final model. The archived validation trace is local only. Use a fresh kernel and a new run ID for the final execution. Never switch the test flag interactively after fitting.

The drawing specifies final inference. During validation, Evaluation substitutes Clean Data and Feature Data for Test Data in its execution trace. The history of whole-dataset exploration, cleaning, profiling and quality checks includes the future holdout. No holdout predictions entered model comparison. The data are not a blind external sample. Avoid changing predictors based on full-data correlations. Treat LDA features as provisional until their training corpus is known. Run an exclusion sensitivity analysis on development data only. Warm latency covers prediction and inverse transformation on 100 evenly spaced articles and excludes feature preparation and dashboard overhead.

Run the project notebook from online_news_popularity_prediction_crispdm in a clean bi_analytics kernel through **Metrics and execution bundle**. For local checks set BEAM_TRIPLESTORE=off before starting Jupyter. The submitted run still needs course synchronization. The report cell is deliberately outside this check. Use the repository requirements and the bundle's software versions. Run `python verify_evaluation.py RUN_ID` from the repository root against a baseline run. It executes the test branch on synthetic observations only and checks the stored validation graph and CSV. Each run has its own scores.csv and evaluation.png. Timing varies with hardware and load.

## Handoff for 4a–g and 5a

The interim split is preserved. Of 39,644 records, 37,401 remain (94.34%). The 100% quality score refers to retained rows satisfying the listed checks. Excluding textless articles restricts the deployment population. Days before collection define training (>258, 23,885), validation (157–258, 5,989) and sealed test (30–156, 7,527). The split guards publication order, although the outcomes were measured at one crawl. Historical labels may include shares accrued after the validation period began. A prospective study needs fixed follow-up and a lag before training. Verify upstream topic and vocabulary fitting before claiming real-time availability.

Murat should justify the algorithm and tuning range, record each trial in Train with s.note and s.add, plot training and validation losses and document selection. Use feature_data.loc[older, predictor_columns] for training and the complement for validation. Fit preprocessing inside each pipeline. Predict log10 shares. Use log RMSE for selection and check channel errors. Keep seeds and full parameters. Set selected_estimator to the chosen cloneable estimator in Train. Review validation with final_test False. Lock settings in Git before enabling final_test for a single clean run. This refits on all 29,874 development articles and recomputes all constants. No tuning on test. Add model-specific interpretation, timing and shared deployment review. Refresh the diagram if the final workflow changes.

## 5b–e | Validation evidence

| Constant fitted on training | MAE shares | RMSE shares | log10 RMSE | Within factor two |
|---|---:|---:|---:|---:|
| Mean on log scale | 2194.82 | 6921.45 | 0.3757 | 64.95% |
| Median | 2158.70 | 6987.41 | 0.3846 | 69.89% |
| Arithmetic mean | 3045.54 | 6800.26 | 0.4793 | 33.44% |

The raw mean reduces squared loss on extreme observations at substantial cost to typical predictions. Exponentiating a log prediction estimates a geometric center. It does not generally estimate expected raw shares. Compare any final estimator with each constant on identical observations. Log R² uses the evaluation mean as its denominator, which explains a slightly negative score for the training log mean.

[Johnson and Weinberger, Stanford CS229, 2016, Results](https://cs229.stanford.edu/proj2016/poster/JohnsonWeinberger-PredictingSocialMediaShares-poster.pdf) report linear, ridge and lasso test RMSE of 12,254, 12,289 and 12,265 shares respectively on 12,819 cases. Our validation RMSEs are lower numerically. Different sample sizes, filters, exposure periods and extreme values preclude superiority claims. [Applied Sciences 13 (2023), 8438, Fig. 6](https://doi.org/10.3390/app13148438) compares feature selection on the same dataset using MAE and RMSE. FSNT and RFHFS reach minima around 18 features in that experiment. Its feature counts cannot be transferred directly to our 53 predictors. No matched chronological state-of-the-art estimate was established.

Figure A compares log loss. B shows that Other (773 articles, unassigned channel) has the largest median absolute log error, 0.283 versus 0.221 pooled. Its 128.01% ratio passes 150%, yet mean signed log error is −0.185 versus +0.108 for World. This matters if promotion depends on forecasts. Other mixes unknown topics and cannot identify a demographic group. C shows why a constant underestimates viral stories. These are descriptive results. Recheck counts and direction after selection and quantify uncertainty by resampling whole publication days before consequential use.

## 6a–d and submission checks

Keep predictions hidden from editors during initial validation. The log mean fails R² and overprediction gates. A passing channel ratio alone cannot establish fairness. Monitor all seven offline criteria weekly with mature labels, investigate subgroup exposure and retain independent editorial review. Check end-to-end dashboard latency separately from warm inference. Only after technical review, randomize editor teams, predefine the article population and 30-day window, and estimate relative uplift against controls with team-level uncertainty. Track coverage of public-interest topics and suspend the pilot if it falls. Offline records cannot establish the 10% causal target.

The notebook uses the existing T4B graph. Evaluation records actual validation inputs and uses the generator's decimal formatter to avoid invalid scientific notation. Keep these adjustments when regenerating. AI disclosure for review: OpenAI Codex assisted with implementation, debugging, literature lookup, interpretation and documentation. Verify any additional TUWEL disclosure requirements before submission.

Pending after the model run: check the central graph, prepare the ACM report including revised sections 1–3, figures with captions and references, attribution and reproducibility discussion. Package BI2026_gr055_12551216_12402398.zip with the same-stem PDF, notebook, drawing, provenance and auxiliary files including project and ontology Turtle files. Review together before TUWEL upload.

