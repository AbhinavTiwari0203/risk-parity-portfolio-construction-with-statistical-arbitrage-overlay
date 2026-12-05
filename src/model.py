"""Transparent risk budgeting and cross-sectional relative-value signals."""
import numpy as np
from scipy.optimize import minimize

def covariance(x, shrink=.20):
    s=np.cov(x,rowvar=False)*252
    return (1-shrink)*s+shrink*np.diag(np.diag(s))+np.eye(s.shape[0])*1e-8

def contributions(w,s):
    v=w@s@w
    return w*(s@w)/v

def risk_budget(s,b):
    b=np.asarray(b,dtype=float); b/=b.sum()
    scale=np.sqrt(np.diag(s)); corr=s/np.outer(scale,scale)
    def f(x): return .5*x@corr@x-b@np.log(x)
    opt=minimize(f,np.sqrt(b),jac=lambda x:corr@x-b/x,
                 bounds=[(1e-9,None)]*len(b),method='L-BFGS-B',
                 options={'ftol':1e-14,'gtol':1e-10,'maxiter':2000})
    w=opt.x/scale; w/=w.sum()
    if np.max(abs(contributions(w,s)-b))>1e-4:
        raise RuntimeError('Risk budget failed')
    return w

def neutral_rank(signal,groups):
    w=np.zeros(len(signal))
    for g in np.unique(groups):
        ids=np.where(groups==g)[0]
        order=ids[np.argsort(signal[ids],kind='stable')]
        k=max(1,len(ids)//3)
        w[order[:k]]=-.5/k; w[order[-k:]]=.5/k
    return w/len(np.unique(groups))

def overlay(hist,groups):
    # Price-only proxies, not merger or event arbitrage.
    vol=np.maximum(hist[-63:].std(axis=0),1e-5)
    long=neutral_rank(hist[-252:-21].sum(axis=0)/vol,groups)
    medium=neutral_rank(-hist[-63:].sum(axis=0)/vol,groups)
    short=neutral_rank(-hist[-5:].sum(axis=0)/vol,groups)
    return np.array([long,medium,short])
