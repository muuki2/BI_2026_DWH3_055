# Group 055 | Student B evaluation handoff

Julia Bogdani (12402398) • Murat Kolic (12551216, A) • 11 January 2027

## Current feature policy

Keep [attributes.csv](online_news_popularity_prediction_crispdm/attributes.csv) beside the notebook, including in the submission archive. Run the notebook from that folder in a fresh kernel. Data Exploration loads the dictionary before Feature Engineering. Use only predictor_columns for X. Current selection has 48 fields. Previous validation runs recorded 53 and remain historical. The three constants depend on training outcomes only. No new performance estimate is claimed for the changed policy.

[Source evidence and benchmark protocols](docs/feature_evidence.md) explains the time-of-availability checks, CSV schema and divergent publication results. From the repository root, run `python test_feature_policy.py` for a synthetic offline integration test without any access to the news CSV. Its temporary fixture graphs are discarded and never sent to the course service. This is a software test, not a new experiment on the dataset.

## Reproduction

Audit run `8abefa46e376` uses notebook commit `440745b`. From the repository root, the historical checks below require assertions enabled. The independent audit script reads the complete original CSV for split reconstruction. Skip it when holdout access is prohibited.

```sh
python verify_evaluation.py 8abefa46e376
python audit_validation.py 8abefa46e376
```

The second script independently derives the calendar boundaries and recomputes the 24 validation rows. It requires the untracked CSV under the notebook's OnlineNewsPopularity directory. The first script also tests stale state and a synthetic final fit. These checks assume the current baseline protocol and group 055, so extend them for the final model. The archived validation trace is local only. Use a fresh kernel and a new run ID for the final execution. Never switch the test flag interactively after fitting.

The drawing specifies final inference. During validation, Evaluation substitutes Clean Data and Feature Data for Test Data in its execution trace. The history of whole-dataset exploration, cleaning, profiling and quality checks includes the future holdout. No holdout predictions entered model comparison. The data are not a blind external sample. Avoid changing predictors based on full-data correlations. Exclude the supplied LDA columns. A past-only fit has not been verified. Warm latency covers prediction and inverse transformation on 100 evenly spaced articles and excludes feature preparation and dashboard overhead.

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

The [full Stanford report](https://cs229.stanford.edu/proj2016/report/JohnsonWeinberger-PredictingNewsSharing-report.pdf) gives a Lasso test RMSE of 12,696 shares. Its poster reports different estimates. See [the study comparison](docs/feature_evidence.md) for the complete distinction between report, poster, peer-reviewed regression evidence and classification results. No directly matched comparison supports a superiority claim.

Figure A compares log loss. B shows that Other (773 articles, unassigned channel) has the largest median absolute log error, 0.283 versus 0.221 pooled. Its 128.01% ratio passes 150%, yet mean signed log error is −0.185 versus +0.108 for World. This matters if promotion depends on forecasts. Other mixes unknown topics and cannot identify a demographic group. C shows why a constant underestimates viral stories. These are descriptive results. Recheck counts and direction after selection and quantify uncertainty by resampling whole publication days before consequential use.

## 6a–d and submission checks

Keep predictions hidden from editors during initial validation. The log mean fails R² and overprediction gates. A passing channel ratio alone cannot establish fairness. Monitor all seven offline criteria weekly with mature labels, investigate subgroup exposure and retain independent editorial review. Check end-to-end dashboard latency separately from warm inference. Only after technical review, randomize editor teams, predefine the article population and 30-day window, and estimate relative uplift against controls with team-level uncertainty. Track coverage of public-interest topics and suspend the pilot if it falls. Offline records cannot establish the 10% causal target.

The notebook uses the existing T4B graph. Evaluation records actual validation inputs and uses the generator's decimal formatter to avoid invalid scientific notation. Keep these adjustments when regenerating. AI disclosure for review: OpenAI Codex assisted with implementation, debugging, literature lookup, interpretation and documentation. Verify any additional TUWEL disclosure requirements before submission.

Pending after the model run: check the central graph, prepare the ACM report including revised sections 1–3, figures with captions and references, attribution and reproducibility discussion. Package BI2026_gr055_12551216_12402398.zip with the same-stem PDF, notebook, drawing, provenance and auxiliary files including project and ontology Turtle files. Review together before TUWEL upload.


## Historical run inventory

The assignment asks for repeated and interrupted runs. The following earlier offline validation traces were recovered from the isolated working clone. These are development history, not additional independent observations. Keep their original bytes and separate run IDs. The project drawing and historical bundles remain unchanged.

| Run | Reason and limitation |
|---|---|
| ad1e8f8d4868 and 0437fb4a4cbb | First baseline execution and parallel kernel retry during startup. The logged Git revision points to the base commit before edits. The original generator used exponential notation for a decimal R². Do not import these as canonical measurements. |
| f3c54bf32a5f | Interrupted before Infer could start due to an indentation error. Only through Train is available. There is no successful evaluation or compiled bundle for this attempt. |
| c6bfaa5f53cb | Rerun after indentation repair, before the synthetic selected-estimator comparison fix. An amended local revision may not be reachable on GitHub. |
| 840947ec63e7 | First archived baseline after the comparison fix. |
| 8abefa46e376 | Audited baseline with revised timing and lineage. Use this for historical scores. |

Only actual generated files are preserved. No retrospective run is presented as a successful execution of the latest policy. Distinguish these runs from the earlier team and interim experiments already in the provenance directory.
