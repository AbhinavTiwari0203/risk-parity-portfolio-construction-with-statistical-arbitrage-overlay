import unittest
import numpy as np
from src.model import risk_budget,contributions,covariance,neutral_rank
from src.data import synthetic,BUDGET,GROUPS
from run import backtest
class Tests(unittest.TestCase):
    def test_diagonal(self):
        s=np.diag([.04,.01,.09]); w=risk_budget(s,np.ones(3))
        np.testing.assert_allclose(w,(1/np.sqrt(s.diagonal()))/(1/np.sqrt(s.diagonal())).sum(),atol=1e-5)
    def test_risk_budget(self):
        a=np.random.default_rng(2).normal(size=(8,8));s=a@a.T+np.eye(8)
        w=risk_budget(s,BUDGET);np.testing.assert_allclose(contributions(w,s),BUDGET,atol=1e-4)
        self.assertAlmostEqual(w.sum(),1);self.assertTrue((w>0).all())
    def test_covariance(self):
        x=np.random.default_rng(4).normal(size=(20,8));self.assertTrue((np.linalg.eigvalsh(covariance(x))>0).all())
    def test_neutral(self):
        w=neutral_rank(np.arange(36),GROUPS)
        self.assertAlmostEqual(np.abs(w).sum(),1)
        for g in np.unique(GROUPS):self.assertAlmostEqual(w[GROUPS==g].sum(),0)
    def test_no_future_leakage(self):
        a,e,y,_=synthetic();a=a.iloc[:340].copy();e=e.iloc[:340].copy()
        r,log=backtest(a,e,y);a.iloc[300:]*=2;e.iloc[300:]*=2
        q,new=backtest(a,e,y);np.testing.assert_allclose(r.iloc[:48],q.iloc[:48])
        np.testing.assert_allclose(log.iloc[0,1:].astype(float),new.iloc[0,1:].astype(float))
    def test_audit(self):
        a,e,y,_=synthetic();r,log=backtest(a.iloc[:350],e.iloc[:350],y)
        self.assertTrue(np.isfinite(r).all().all());self.assertLess(log.max_budget_error.max(),1e-4);self.assertLessEqual(log.combined_gross.max(),2+1e-9)
if __name__=='__main__':unittest.main()
