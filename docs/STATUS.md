# Status — 13 December 2026

First working milestone complete. Owner: this directory only. GitHub publication was explicitly authorized after local verification. The code, documentation and measured artifacts are pushed to the private repository https://github.com/marveedesigns/accountable-ai-audit-lab on main; visibility and upstream tracking were verified. All seven tests passed again before publication, and the existing evidence manifest verified. Raw downloads, the local environment, review databases and local agent instructions are excluded. No public application deployment, proprietary data or shared environment changes.

## Completed and measured

Official UCI archive downloaded and SHA-256 verified. The official code table and R reader were inspected before encoding. Correct positive target is bad credit (original kredit=0); categorical domains include the unused purpose code 8. No sex labels were derived. Validation checks row count, column order, integer types, missingness, code domains, numeric plausibility and benchmark target counts.

Latest run: `22f34a618f298e8d`, under `artifacts/`. Train/validation/test sizes 600/200/200, each stratified at 30% bad. Train-only preprocessing, fixed model parameters and validation-only selection. No test-driven parameter changes. The earlier two development artifacts have identical numerical metrics; later IDs add source snapshots and reporting. They are retained, not overwritten.

|Model|Test AUC|Brier|Balanced accuracy|Threshold|
|---|---:|---:|---:|---:|
|Logistic (validation selected)|0.793452|0.165402|0.720238|0.26|
|Tree|0.740536|0.181928|0.689286|0.29|

Logistic at its selected threshold: age<30 n=89, bad=37, FPR 21/52=0.404 (Wilson 95% 0.282–0.539), FNR 6/37=0.162 (0.077–0.311). Age>=30 n=111, bad=23, FPR 27/88=0.307 (0.220–0.410), FNR 7/23=0.304 (0.156–0.509). Broad overlapping intervals warrant caution. All cut-25/35 sensitivity results, raw-score calibration bins, threshold-0.5 comparison, bootstrap intervals and counts are in report.json and RESULTS.md. No fairness certification or Nigerian default-probability claim is made.

Evidence includes fitted models, source/requirements snapshots, exact splits, code table, provenance and SHA-256 manifest. Selected-model test decisions include partial log-odds explanations (or tree paths if the tree is selected), benchmark labels, source row IDs and review queue reasons. SQLite stores human judgments separately. The local UI exposes metrics, complete result JSON, pending review form and audit export.

## Verification

Executed `./run.ps1`: **7 tests passed**, then real-data experiment completed. Tests cover schema/target direction, category handling and train-only scaling, stratified disjoint splits, threshold selection, error semantics/uncertainty, review validation/duplicate rejection, and HTTP result/queue/review/export behavior including origin rejection. HTTP tests use only temporary explicitly synthetic evidence and do not populate the real review database.

The first sandbox test attempt was blocked by Windows temporary-directory permissions. Rerunning with execution approval passed; this was an environment restriction, not a failing model check. Python 3.13.2 and installed versions are pinned in requirements.txt and recorded in run config. The bundled runtime was inspected first; it lacked SciPy, so dependencies were installed only in this project's .venv. Initial Python venv bootstrap and dataset network access also needed execution approval. The calibration SVG and local HTML are generated/served; automated HTTP behavior is tested, but a visual browser review has not been performed.

## Commands

```powershell
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
./run.ps1
.venv/Scripts/python.exe -m auditlab.server
```

Open http://127.0.0.1:8765 after starting the server. The server is not required for experiments. No background production service is installed.

## Deferred

NestJS, React, PostgreSQL, authentication, review amendments, repeated resampling, separately fitted calibration, blinded human review, cost-sensitive policy studies and geographic/temporal external validation. The current local research interface intentionally has no real lending actions. Governance and model limitations are documented separately.
