# Accountable AI Audit Lab

How do model choice and decision thresholds affect held-out performance, age-group errors and human-review evidence? This first milestone is a working local research tool using only the public UCI South German Credit benchmark.

## Run

Windows PowerShell, Python 3.13.2 (tested):

```powershell
cd accountable-ai-audit-lab
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
./run.ps1
```

After setup, **`./run.ps1`** runs tests and the experiment. Initial acquisition needs internet access to UCI; later runs use the checksum-verified local archive. No activation or global packages are needed. A matching existing run is checksum-verified and reused; changed source/runtime produces a new ID. To recompute from scratch, use a fresh copy with source and requirements but without artifacts; retain seeds and splits.

```powershell
.venv/Scripts/python.exe -m auditlab.server
```

Open [the local results and review interface](http://127.0.0.1:8765). Stop with Ctrl+C. This milestone uses Python/stdlib HTTP and SQLite. NestJS/PostgreSQL/React are deferred until the research workflow warrants a larger interface.

## Measured results

|Model|Test ROC-AUC|Test Brier|Test balanced accuracy|Validation threshold|
|---|---:|---:|---:|---:|
|Logistic regression|0.793|0.165|0.720|0.26|
|Decision tree|0.741|0.182|0.689|0.29|

Logistic regression was selected on validation performance. Its AUC bootstrap 95% interval is 0.730–0.855; Brier interval is 0.136–0.195. Read [the measured report](artifacts/22f34a618f298e8d/RESULTS.md) and [calibration plot](artifacts/22f34a618f298e8d/calibration.svg). This is one fixed split, not evidence of superiority across populations.

## Implemented

- Official archive and data SHA-256 checks; strict 1,000-row schema and category validation against the corrected code table.
- One-hot encoding of 17 coded fields, train-only scaling of 3 quantitative fields; no inferred sex labels.
- Stratified 600/200/200 train/validation/test split; fixed logistic and constrained-tree baselines; validation-only model and threshold selection.
- Held-out AUC, balanced accuracy, Brier, reliability bins and calibration SVG; bootstrap AUC/Brier intervals; age-group FPR/FNR counts and Wilson intervals at cuts 25, 30 and 35.
- Versioned model/source snapshots, split indices, provenance, decision records, explanations and evidence checksums.
- Local queue with reviewer/rationale validation, duplicate-review protection, separate human judgments and audit export. Tests use explicitly synthetic fixtures; all reported benchmark results use actual UCI data.

## Evidence and API

`auditlab/data.py` owns acquisition/schema, `experiment.py` fitting/selection, `metrics.py` uncertainty, `reporting.py` reports/plots, `review.py` human-review storage and `server.py` the local interface.

Each `artifacts/<run-id>/` contains configuration, splits, provenance, source snapshots, official code table and R reader, two serialized models, `report.json`, `RESULTS.md`, `calibration.svg`, `decisions.jsonl` and a SHA-256 manifest. `artifacts/latest.txt` identifies the current run. Raw public data and review databases are ignored by Git. Only load trusted model artifacts.

API: `GET /api/results`, `GET /api/queue`, `GET /api/export`, `POST /api/reviews`. The UI constructs review requests; direct API clients must supply matching loopback Host and Origin. Export includes historical labels for retrospective research, separately from human review outcomes.

## Scope and attribution

[South German Credit (2019), UCI](https://archive.ics.uci.edu/dataset/522/south+german+credit), [DOI 10.24432/C5X89F](https://doi.org/10.24432/C5X89F), licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Acquisition preserves the official code table and R reader. The 1973–1975 German contracts have heavily oversampled bad credits. `kredit=0` means bad; `1` means good. The combined personal-status/sex variable cannot reliably recover sex. These details follow the corrected South German documentation rather than the older Statlog coding.

Benchmark scores are not Nigerian default-risk estimates. No private KoBank/customer/employer data, real lending decisions, deployment study or legal compliance certification are involved. See [model card](docs/MODEL_CARD.md), [governance note](docs/GOVERNANCE.md), [project brief](docs/PROJECT_BRIEF.md) and [status](docs/STATUS.md).
