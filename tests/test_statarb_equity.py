import unittest
import numpy as np
import pandas as pd
from src.pairs import fit_pair,fit_candidates,next_position
from equity import backtest
class Tests(unittest.TestCase):
    def test_cointegrated_pair(self):
        rng=np.random.default_rng(5);x=np.cumsum(rng.normal(0,.02,600))+5;e=np.zeros(600)
        for i in range(1,600):e[i]=.85*e[i-1]+rng.normal(0,.01)
        m=fit_pair(np.c_[.3+1.3*x+e,x],0,1)
        self.assertLess(m.p,.01);self.assertAlmostEqual(m.beta,1.3,delta=.1);self.assertTrue(2<m.half<15)
        self.assertAlmostEqual(abs(m.weights(1,2)).sum(),1)
    def test_position_state_machine(self):
        for z,p,a,h,expected in [(-2.5,0,0,10,1),(2.5,0,0,10,-1),(-.4,1,3,10,0),(4.1,-1,2,10,0),(-2.5,1,30,10,0),(-1.5,1,2,10,1)]:
            self.assertEqual(next_position(z,p,a,h),expected)
    def test_equity_causality(self):
        rng=np.random.default_rng(7);dates=pd.bdate_range('2010-01-01',periods=320)
        p=pd.DataFrame(100*np.exp(rng.normal(0,.01,(320,20)).cumsum(0)),index=dates)
        y=pd.DataFrame(rng.uniform(0,.05,(320,20)),index=dates)
        r,a=backtest(p,y);y.iloc[290:]=.5;p.iloc[290:]*=2
        s,b=backtest(p,y);np.testing.assert_allclose(r.iloc[:37],s.iloc[:37])
        self.assertEqual(len(a[(a.date==a.date.min()) & (a.strategy=='DividendLowVolERC')]),10)
if __name__=='__main__':unittest.main()
