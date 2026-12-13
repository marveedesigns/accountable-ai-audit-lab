"""Dependency-free artifact plots and readable numerical report."""
def write_report(out, report):
    lines=['# Held-out benchmark results','',f"Run `{report['run_id']}`. Test n=200 (60 bad, 140 good). Positive class: bad credit.",'','|Model|Validation-selected threshold|ROC-AUC (95% bootstrap)|Brier (95% bootstrap)|Balanced accuracy|','|---|---:|---|---|---:|']
    colors={'logistic':'#086f7a','tree':'#b74720'}
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="600" height="510" viewBox="0 0 600 510"><rect width="600" height="510" fill="white"/><g font-family="sans-serif" fill="#182c35"><text x="65" y="25" font-size="19">Held-out benchmark calibration</text><path d="M65 60V450H455" stroke="#333" fill="none"/><path d="M65 450L455 60" stroke="#aaa" stroke-dasharray="5 5"/><text x="150" y="490">Mean benchmark bad-credit score (0–1)</text><text x="65" y="48">Observed bad fraction (0–1)</text>']
    for name,data in report['test'].items():
        m=data['validation_selected']
        lines.append(f"|{name}|{m['threshold']:.2f}|{m['roc_auc']:.3f} ({m['auc_bootstrap95'][0]:.3f}–{m['auc_bootstrap95'][1]:.3f})|{m['brier']:.3f} ({m['brier_bootstrap95'][0]:.3f}–{m['brier_bootstrap95'][1]:.3f})|{m['balanced_accuracy']:.3f}|")
        points=[]
        for b in m['calibration_bins']:
            if not b['n']: continue
            x=65+390*b['mean_score']; yy=450-390*b['observed_bad_fraction']; points.append(f'{x},{yy}')
            svg.append(f'<circle cx="{x}" cy="{yy}" r="5" fill="{colors[name]}"><title>{name}: n={b["n"]}, mean score={b["mean_score"]:.3f}, observed={b["observed_bad_fraction"]:.3f}</title></circle>')
        svg.append(f'<polyline points="{" ".join(points)}" stroke="{colors[name]}" fill="none"/>')
        svg.append(f'<text x="470" y="{80 if name=="logistic" else 105}" fill="{colors[name]}">{name}</text>')
    svg.append('</g></svg>'); (out/'calibration.svg').write_text(''.join(svg),encoding='utf-8')
    lines+=['','![Calibration](calibration.svg)','','Five fixed score bins; sparse bins have unstable observed fractions. Lines connect bin summaries only.','',f"Validation-selected model: **{report['selection']['model']}**. Raw scores were assessed; no calibration adjustment was fitted.",'','## Age comparison at primary cut 30','','|Model/group|n (bad)|FPR (false flags/good), Wilson 95%|FNR (missed bad/bad), Wilson 95%|','|---|---:|---|---|']
    for name,data in report['test'].items():
        for group,g in data['validation_selected']['age_groups']['30'].items():
            def fmt(r):
                return 'undefined (zero denominator)' if r['rate'] is None else f"{r['events']}/{r['denominator']} = {r['rate']:.3f} ({r['wilson95'][0]:.3f}–{r['wilson95'][1]:.3f})"
            lines.append(f"|{name} / {group}|{g['n']} ({g['bad_count']})|{fmt(g['fpr'])}|{fmt(g['fnr'])}|")
    lines+=['','Age cut sensitivity at 25 and 35, fixed-threshold comparisons and all calibration-bin counts are in report.json. Intervals condition on this fitted model and split; they omit training variability, sampling bias and multiplicity. No group difference significance or causal claim is made.','','## Limits','']+['- '+s for s in report['limitations']]
    (out/'RESULTS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
