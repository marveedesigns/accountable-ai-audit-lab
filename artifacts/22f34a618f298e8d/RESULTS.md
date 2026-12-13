# Held-out benchmark results

Run `22f34a618f298e8d`. Test n=200 (60 bad, 140 good). Positive class: bad credit.

|Model|Validation-selected threshold|ROC-AUC (95% bootstrap)|Brier (95% bootstrap)|Balanced accuracy|
|---|---:|---|---|---:|
|logistic|0.26|0.793 (0.730–0.855)|0.165 (0.136–0.195)|0.720|
|tree|0.29|0.741 (0.670–0.812)|0.182 (0.155–0.209)|0.689|

![Calibration](calibration.svg)

Five fixed score bins; sparse bins have unstable observed fractions. Lines connect bin summaries only.

Validation-selected model: **logistic**. Raw scores were assessed; no calibration adjustment was fitted.

## Age comparison at primary cut 30

|Model/group|n (bad)|FPR (false flags/good), Wilson 95%|FNR (missed bad/bad), Wilson 95%|
|---|---:|---|---|
|logistic / age<30|89 (37)|21/52 = 0.404 (0.282–0.539)|6/37 = 0.162 (0.077–0.311)|
|logistic / age>=30|111 (23)|27/88 = 0.307 (0.220–0.410)|7/23 = 0.304 (0.156–0.509)|
|tree / age<30|89 (37)|30/52 = 0.577 (0.442–0.701)|3/37 = 0.081 (0.028–0.213)|
|tree / age>=30|111 (23)|43/88 = 0.489 (0.387–0.591)|3/23 = 0.130 (0.045–0.321)|

Age cut sensitivity at 25 and 35, fixed-threshold comparisons and all calibration-bin counts are in report.json. Intervals condition on this fitted model and split; they omit training variability, sampling bias and multiplicity. No group difference significance or causal claim is made.

## Limits

- 1973-1975 historical German credits; bad credits heavily oversampled.
- Scores describe this benchmark sampling scheme; not Nigerian default risk.
- Age comparisons are descriptive, small-sample and not causal or a fairness certification.
- Combined personal_status_sex cannot reliably recover sex; no sex labels inferred.
- No post-hoc calibration fitted: raw model scores assessed using Brier and fixed-bin reliability tables.
