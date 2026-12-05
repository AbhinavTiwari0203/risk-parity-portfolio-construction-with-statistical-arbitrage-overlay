"""Rolling Engle-Granger pairs, held-out signals and hedge-weight conversion."""
from dataclasses import dataclass
import warnings
import numpy as np
from statsmodels.tsa.stattools import coint, adfuller
from statsmodels.stats.multitest import multipletests

@dataclass
class Pair:
    i:int; j:int; alpha:float; beta:float; mu:float; sd:float; p:float; adf:float; half:float; q:float=1.
    def z(self, logp):
        return (logp[self.i]-self.alpha-self.beta*logp[self.j]-self.mu)/self.sd
    def weights(self,direction,n):
        w=np.zeros(n);w[self.i]=direction/(1+abs(self.beta));w[self.j]=-direction*self.beta/(1+abs(self.beta));return w

def fit_pair(logp,i,j):
    y,x=logp[:,i],logp[:,j]
    X=np.column_stack([np.ones(len(x)),x]);alpha,beta=np.linalg.lstsq(X,y,rcond=None)[0]
    residual=y-alpha-beta*x
    p=float(coint(y,x,trend='c',maxlag=5,autolag='aic')[1])
    # Diagnostic only: residual ADF ordinary p-value is not valid for EG selection.
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore', category=FutureWarning, message='adfuller currently returns.*')
        adf=float(adfuller(residual,maxlag=5,autolag='AIC')[0])
    phi=np.linalg.lstsq(np.column_stack([np.ones(len(residual)-1),residual[:-1]]),residual[1:],rcond=None)[0][1]
    half=-np.log(2)/np.log(phi) if 0<phi<1 else np.inf
    return Pair(i,j,alpha,beta,float(residual.mean()),float(residual.std(ddof=1)),p,adf,half)

def fit_candidates(logp,candidates,qmax=.10):
    models=[fit_pair(logp,i,j) for i,j in candidates]
    q=multipletests([m.p for m in models],method='fdr_bh')[1]
    for m,v in zip(models,q):m.q=float(v)
    return models,[m for m in models if m.q<=qmax and .1<=m.beta<=5 and 2<=m.half<=63 and m.sd>1e-8]

def next_position(z,position,age,half):
    if position:
        if abs(z)>=4 or age>=min(63,max(5,int(3*half))) or (position>0 and z>=-.5) or (position<0 and z<=.5):return 0
        return position
    return -1 if 2<=z<4 else (1 if -4<z<=-2 else 0)
