"""All constructed data here are explicitly synthetic test fixtures."""
import sqlite3
import unittest
import numpy as np
import pandas as pd
from auditlab.data import NAMES,CODES,validate,bad_target
from auditlab.experiment import split_indices,preprocessing,choose_threshold
from auditlab.metrics import errors,rate,calibration
from auditlab.review import connect,submit,export

def synthetic_fixture():
    values={n:[list(CODES[n])[0]]*4 for n in CODES}
    values.update(duration=[12]*4,amount=[1000]*4,age=[20,30,40,50])
    values['credit_risk']=[0,1,0,1]
    return pd.DataFrame(values)[NAMES]

class PipelineTests(unittest.TestCase):
    def test_schema_and_target_direction(self):
        df=synthetic_fixture(); validate(df)
        self.assertEqual(bad_target(df).tolist(),[1,0,1,0])
        for col,value in [('purpose',11),('personal_status_sex',0),('age',-1),('credit_risk',2)]:
            damaged=df.copy(); damaged.loc[0,col]=value
            with self.assertRaises(ValueError): validate(damaged)
        with self.assertRaises(ValueError): validate(df.drop(columns='age'))

    def test_split_is_disjoint_complete_and_stratified(self):
        y=pd.Series([0]*700+[1]*300) # synthetic labels only
        parts=split_indices(y)
        self.assertEqual([len(p) for p in parts],[600,200,200])
        self.assertEqual(len(set(np.concatenate(parts))),1000)
        self.assertEqual([int(y.iloc[p].sum()) for p in parts],[180,60,60])

    def test_categorical_codes_not_continuous_and_train_only_scaling(self):
        df=synthetic_fixture(); features=preprocessing(); features.fit(df.iloc[:2])
        names=features.get_feature_names_out()
        self.assertIn('coded__purpose_8',names) # officially valid but possibly absent
        self.assertFalse(any('sex_male' in n for n in names))
        self.assertEqual(features.named_transformers_['numeric'].mean_[2],25)
        invalid=df.copy(); invalid.loc[0,'purpose']=99
        with self.assertRaises(ValueError): features.transform(invalid)

    def test_error_semantics_and_uncertainty(self):
        result=errors(np.array([0,0,1,1]),np.array([1,0,0,0]))
        self.assertEqual(result['fpr']['rate'],.5)
        self.assertEqual(result['fnr']['rate'],1)
        self.assertIsNone(rate(0,0)['rate'])
        self.assertGreater(rate(0,10)['wilson95'][1],0)
        self.assertLess(rate(10,10)['wilson95'][0],1)
        self.assertEqual(sum(b['n'] for b in calibration(np.array([0,1]),np.array([0.,1.]))),2)

    def test_threshold_uses_validation_scores(self):
        self.assertLess(choose_threshold(np.array([0,0,1,1]),np.array([.1,.2,.3,.4])),.4)

    def test_review_requires_queued_id_rationale_and_no_duplicate(self):
        db=connect(':memory:')
        rows=[{'decision_id':'synthetic-1','run_id':'synthetic','queue_reason':'near_threshold'}]
        with self.assertRaises(ValueError): submit(db,rows,'unknown','agree_with_flag','tester','Fixture review rationale')
        with self.assertRaises(ValueError): submit(db,rows,'synthetic-1','agree_with_flag','tester','short')
        submit(db,rows,'synthetic-1','needs_more_information','tester','Clearly synthetic fixture review')
        with self.assertRaises(sqlite3.IntegrityError): submit(db,rows,'synthetic-1','agree_with_flag','tester','Duplicate synthetic review')
        self.assertEqual(export(db,'synthetic')[0]['outcome'],'needs_more_information')
        self.assertEqual(export(db,'other'),[])
        db.close()

if __name__=='__main__': unittest.main()
