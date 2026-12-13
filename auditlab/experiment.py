"""Run with .venv/Scripts/python -m auditlab.experiment."""
import importlib.metadata
import json
import platform
import shutil
from pathlib import Path

import joblib
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import balanced_accuracy_score, brier_score_loss

from .data import ROOT, NUMERIC, CATEGORICAL, CODES, URL, DATA_SHA, ARCHIVE_SHA, load, bad_target, sha
from .metrics import evaluate
from .reporting import write_report

def split_indices(y):
    train, rest = train_test_split(np.arange(len(y)), test_size=.4, stratify=y, random_state=42)
    val, test = train_test_split(rest, test_size=.5, stratify=y.iloc[rest], random_state=43)
    return train,val,test

def preprocessing():
    return ColumnTransformer([('numeric',StandardScaler(),NUMERIC),('coded',OneHotEncoder(categories=[list(CODES[n]) for n in CATEGORICAL],handle_unknown='error',sparse_output=False),CATEGORICAL)])

def choose_threshold(y,p):
    grid=np.arange(.1,.901,.01)
    # Ties prefer the threshold closest to 0.5, then the smaller threshold.
    return float(max(grid,key=lambda t:(balanced_accuracy_score(y,p>=t),-abs(t-.5),-t)))

def dump(path,obj):
    path.write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n',encoding='utf-8')

def main():
    df=load(); y=bad_target(df); X=df.drop(columns='credit_risk')
    train,val,test=split_indices(y)
    source_files=sorted((ROOT/'auditlab').glob('*.py'))
    source_hashes={p.name:sha(p.read_bytes()) for p in source_files}
    source_hashes['requirements.txt']=sha((ROOT/'requirements.txt').read_bytes())
    versions={p:importlib.metadata.version(p) for p in ['numpy','pandas','scipy','scikit-learn','joblib']}
    config={'schema_version':1,'data_sha256':DATA_SHA,'source_hashes':source_hashes,'versions':versions,'python':platform.python_version(),'split_seeds':[42,43],'threshold_grid':[.1,.9,.01],'positive_class':'bad credit (original kredit=0)','primary_age_cut':30,'sensitivity_age_cuts':[25,35],'bootstrap_seed':71,'bootstrap_repeats':1000,'protocol':'Fixed models; fit train only; choose threshold and model by validation only; no refit; test never used for selection.'}
    run_id=sha(json.dumps(config,sort_keys=True).encode())[:16]
    out=ROOT/'artifacts'/run_id
    if out.exists():
        for name,digest in json.loads((out/'manifest.json').read_text()).items():
            if sha((out/name).read_bytes()) != digest: raise ValueError('Existing evidence checksum mismatch')
        (ROOT/'artifacts/latest.txt').write_text(run_id,encoding='utf-8')
        print(f'Verified existing immutable run: {out}. See report.json.'); return
    out.mkdir(parents=True)
    dump(out/'config.json',config)
    dump(out/'split.json',{name:[int(i) for i in rows] for name,rows in [('train',train),('validation',val),('test',test)]})
    dump(out/'provenance.json',{'dataset':'South German Credit (2019), UCI, DOI 10.24432/C5X89F','url':URL,'license':'CC BY 4.0','archive_sha256':ARCHIVE_SHA,'data_sha256':DATA_SHA,'rows':1000,'bad':300,'good':700})
    (out/'source').mkdir()
    for p in source_files: shutil.copy2(p,out/'source'/p.name)
    shutil.copy2(ROOT/'requirements.txt',out/'source/requirements.txt')
    for name in ['codetable.txt','read_SouthGermanCredit.R']:
        shutil.copy2(ROOT/'data/raw'/name,out/name)
    models={'logistic':LogisticRegression(C=1,max_iter=2000,random_state=42),'tree':DecisionTreeClassifier(max_depth=4,min_samples_leaf=25,random_state=42)}
    fitted={}; validation={}
    for name,estimator in models.items():
        model=Pipeline([('features',preprocessing()),('classifier',estimator)])
        model.fit(X.iloc[train],y.iloc[train]); fitted[name]=model
        p=model.predict_proba(X.iloc[val])[:,1]
        t=choose_threshold(y.iloc[val],p)
        validation[name]={'selected_threshold':t,'balanced_accuracy':float(balanced_accuracy_score(y.iloc[val],p>=t)),'brier':float(brier_score_loss(y.iloc[val],p))}
    selected=max(validation,key=lambda n:(validation[n]['balanced_accuracy'],-validation[n]['brier'],n))
    report={'run_id':run_id,'selection':{'model':selected,'criterion':'Maximum validation balanced accuracy at validation-selected threshold; ties lower validation Brier','validation':validation},'test':{},'limitations':['1973-1975 historical German credits; bad credits heavily oversampled.','Scores describe this benchmark sampling scheme; not Nigerian default risk.','Age comparisons are descriptive, small-sample and not causal or a fairness certification.','Combined personal_status_sex cannot reliably recover sex; no sex labels inferred.','No post-hoc calibration fitted: raw model scores assessed using Brier and fixed-bin reliability tables.']}
    records=[]
    for name,model in fitted.items():
        p=model.predict_proba(X.iloc[test])[:,1]; t=validation[name]['selected_threshold']
        report['test'][name]={'fixed_0.5':evaluate(y.iloc[test],p,.5,X.iloc[test].age),'validation_selected':evaluate(y.iloc[test],p,t,X.iloc[test].age)}
        joblib.dump(model,out/f'{name}.joblib')
        if name!=selected: continue
        for row,score in zip(test,p):
            feature_values=model.named_steps['features'].transform(X.iloc[[row]])[0]
            feature_names=model.named_steps['features'].get_feature_names_out()
            classifier=model.named_steps['classifier']
            if name=='logistic':
                contributions=feature_values*classifier.coef_[0]
                order=np.argsort(-abs(contributions))[:5]
                explanation={'kind':'largest absolute log-odds contributions versus encoded zero reference; not causal','intercept':float(classifier.intercept_[0]),'terms':[{'feature':str(feature_names[j]),'contribution':float(contributions[j])} for j in order]}
            else:
                tree=classifier.tree_; nodes=classifier.decision_path(feature_values.reshape(1,-1)).indices
                explanation={'kind':'tree path; descriptive, not causal','conditions':[{'feature':str(feature_names[tree.feature[j]]),'value':float(feature_values[tree.feature[j]]),'operator':'<=' if feature_values[tree.feature[j]]<=tree.threshold[j] else '>','threshold':float(tree.threshold[j])} for j in nodes if tree.feature[j]>=0]}
            records.append({'decision_id':f'{run_id}-{int(row):04d}','run_id':run_id,'model':name,'source_row_zero_based':int(row),'benchmark_bad_score':float(score),'threshold':t,'model_decision':'flag_for_review' if score>=t else 'below_flag_threshold','queue_reason':'above_threshold' if score>=t else ('near_threshold' if abs(score-t)<=.1 else None),'age':int(X.iloc[row].age),'explanation':explanation,'historical_bad_label':int(y.iloc[row]),'scope':'public historical benchmark; no real lending action'})
    dump(out/'report.json',report)
    write_report(out,report)
    (out/'decisions.jsonl').write_text(''.join(json.dumps(r,allow_nan=False)+'\n' for r in records),encoding='utf-8')
    dump(out/'manifest.json',{p.relative_to(out).as_posix():sha(p.read_bytes()) for p in out.rglob('*') if p.is_file()})
    (ROOT/'artifacts/latest.txt').write_text(run_id,encoding='utf-8')
    print(json.dumps({'run_id':run_id,'selected':selected,'validation':validation,'test':{n:{m:v['validation_selected'][m] for m in ['roc_auc','brier','balanced_accuracy']} for n,v in report['test'].items()}},indent=2))

if __name__=='__main__': main()
