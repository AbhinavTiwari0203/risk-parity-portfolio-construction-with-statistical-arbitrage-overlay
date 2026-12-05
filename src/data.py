"""Synthetic controlled experiment and optional observed-return input."""
import numpy as np
import pandas as pd

ASSETS=['US_EQ','INTL_EQ','EM_EQ','UST','INTL_BOND','GOLD','COMMODITY','TIPS']
BUDGET=np.array([.4/3]*3+[.4/2]*2+[.2/3]*3)
GROUPS=np.repeat(np.arange(6),6)
STOCKS=[f'STOCK_{i:02}' for i in range(36)]

def synthetic(seed=42):
    rng=np.random.default_rng(seed)
    dates=pd.bdate_range('2005-01-03','2025-12-31')
    n=len(dates); state=np.zeros(n,dtype=int)
    transition=np.array([[.985,.008,.007],[.025,.962,.013],[.025,.008,.967]])
    for i in range(1,n): state[i]=rng.choice(3,p=transition[state[i-1]])
    means=np.array([[.08,.035,.025],[-.35,.065,-.04],[-.12,-.13,.18]])/252
    vols=np.array([[.14,.055,.16],[.32,.09,.24],[.22,.13,.25]])/np.sqrt(252)
    z=rng.normal(size=(n,3)); f=means[state]+vols[state]*z
    load=np.array([[1,0,0],[.9,0,.1],[1.15,0,.15],[0,1,0],[.05,.8,0],[0,.1,.65],[.1,0,1],[.05,.6,.4]])
    a=f@load.T+rng.normal(size=(n,8))*np.array([.04,.07,.1,.015,.035,.12,.1,.03])/np.sqrt(252)
    sector=rng.normal(0,.09/np.sqrt(252),(n,6))
    e=f[:,0,None]*rng.uniform(.65,1.3,36)+sector[:,GROUPS]+rng.normal(0,.18/np.sqrt(252),(n,36))
    # No engineered alpha. Characteristic is fixed at inception in simulation.
    yields=rng.uniform(.005,.065,36)
    return pd.DataFrame(a,index=dates,columns=ASSETS),pd.DataFrame(e,index=dates,columns=STOCKS),yields,pd.Series(state,index=dates)
