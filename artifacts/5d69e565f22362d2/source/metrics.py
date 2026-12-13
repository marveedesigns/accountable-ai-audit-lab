import math
import numpy as np
from sklearn.metrics import roc_auc_score, brier_score_loss, balanced_accuracy_score, confusion_matrix

def rate(k, n):
    if not n:
        return {'events':int(k), 'denominator':0, 'rate':None, 'wilson95':None}
    z = 1.959963984540054
    p = k/n
    center = (p + z*z/(2*n))/(1+z*z/n)
    half = z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n)
    return {'events':int(k), 'denominator':int(n), 'rate':float(p), 'wilson95':[center-half, center+half]}

def errors(y, pred):
    tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0,1]).ravel()
    return {'n':len(y), 'bad_count':int(sum(y)), 'confusion_tn_fp_fn_tp':[int(v) for v in [tn,fp,fn,tp]], 'fpr':rate(fp,fp+tn), 'fnr':rate(fn,fn+tp)}

def calibration(y, p):
    bins=[]
    for left in np.linspace(0, .8, 5):
        right=left+.2
        mask=(p>=left)&((p<right) if right < .999 else (p<=1))
        bins.append({'lower':float(left), 'upper':float(right), 'n':int(mask.sum()), 'mean_score':float(p[mask].mean()) if mask.any() else None, 'observed_bad_fraction':float(y[mask].mean()) if mask.any() else None})
    return bins

def evaluate(y, p, threshold, age):
    y,p,age=map(np.asarray,(y,p,age))
    pred=(p>=threshold).astype(int)
    rng=np.random.default_rng(71)
    aucs=[]; briers=[]
    for _ in range(1000):
        idx=rng.integers(0,len(y),len(y))
        if len(np.unique(y[idx]))==2:
            aucs.append(roc_auc_score(y[idx],p[idx]))
        briers.append(brier_score_loss(y[idx],p[idx]))
    groups={}
    for cut in [25,30,35]:
        groups[str(cut)]={}
        for label,mask in [(f'age<{cut}',age<cut),(f'age>={cut}',age>=cut)]:
            groups[str(cut)][label]=errors(y[mask],pred[mask])
    return {'threshold':float(threshold), 'roc_auc':float(roc_auc_score(y,p)), 'auc_bootstrap95':np.quantile(aucs,[.025,.975]).tolist(), 'brier':float(brier_score_loss(y,p)), 'brier_bootstrap95':np.quantile(briers,[.025,.975]).tolist(), 'balanced_accuracy':float(balanced_accuracy_score(y,pred)), **errors(y,pred), 'calibration_bins':calibration(y,p), 'age_groups':groups}
