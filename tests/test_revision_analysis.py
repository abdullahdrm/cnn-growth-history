"""Scientific definitions and accounting invariants for new analysis code."""
import unittest
import numpy as np
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from run_analysis import functional_pair, cka_distance, model_pairs


class RevisionAnalysisTests(unittest.TestCase):
    def test_error_partition_and_disagreement(self):
        y=np.array([0,0,0,0,0]);a=np.array([0,0,1,1,1]);b=np.array([0,1,0,1,2])
        r=functional_pair(a,b,y)
        self.assertAlmostEqual(r['disagreement'],.6)
        self.assertAlmostEqual(r['both_correct'],.2)
        self.assertAlmostEqual(r['both_wrong'],.4)
        self.assertAlmostEqual(r['error_jaccard'],.5)

    def test_empty_error_union_is_undefined(self):
        a=np.arange(4)
        self.assertIsNone(functional_pair(a,a,a)['error_jaccard'])

    def test_cka_invariance_and_different_features(self):
        x=np.array([[1.,0],[0,1],[-1,0],[0,-1]])
        a=x@x.T;b=(x[:,0:1]@x[:,0:1].T)
        self.assertAlmostEqual(cka_distance(a,7*a),0)
        self.assertAlmostEqual(cka_distance(a,b),1-1/np.sqrt(2))

    def test_pair_population_counts(self):
        from collections import Counter
        self.assertEqual(Counter(k for k,_,_ in model_pairs(True)),{'paired_PO':5,'within_P':10,'within_O':10,'unmatched_PO':20})


if __name__=='__main__':unittest.main()
