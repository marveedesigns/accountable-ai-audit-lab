## Project 3: Accountable AI decision-audit sandbox

Suggested repository: `accountable-ai-audit-lab`.

**Question:** How do model choice and decision thresholds affect predictive performance, subgroup error rates and the evidence available for human review?

**Best alignment:** EMILDAI and DEAI. It gives a coherent research extension to your fintech and enterprise-workflow experience. EMILDAI's [research publications](https://emildai.eu/research/publications/) include work on algorithmic creditworthiness; that is a relevant precedent, not an endorsement of this project.

**Minimum scope:**
1. Use a licensed public benchmark with a documented data dictionary. [South German Credit](https://archive.ics.uci.edu/dataset/522/south+german+credit) is a small starting point, with historical and sampling limitations. Its combined sex/marital-status field cannot reliably recover sex: use a documented age grouping for the first subgroup study, with sensitivity checks, rather than inventing sex labels.
2. Build a reproducible ingestion, validation and feature pipeline; compare logistic regression with a tree-based model.
3. Report ROC-AUC, balanced accuracy, calibration/Brier score and subgroup false-positive/false-negative rates, including sample counts and uncertainty.
4. Compare thresholds chosen on validation data, then evaluate once on an untouched test set. Discuss trade-offs rather than declaring one model universally fair.
5. Implement a human-review queue, versioned decision records, explanations and an audit export. Use a small NestJS/PostgreSQL API and React UI only where they demonstrate these behaviours.
6. Write a model card and a short governance note identifying intended use, affected people, data limitations, review mechanisms and unresolved questions. Specific legal claims require primary legal sources; the tool must not claim to certify compliance.

**Scope limit:** this is a research demonstration on historical data, not a Nigerian credit product or an addition to KoBank's live decision process. Do not publish customer/employer data or proprietary code. Public benchmark prevalence does not establish real-world default probabilities.

**Effort estimate:** 35-50 hours for the study and thin interface; 55-75 with a fuller workflow.
