"""Run the controlled experiment; all trades use information through t-1."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from src.data import synthetic,BUDGET,GROUPS
from src.model import covariance,risk_budget,contributions,overlay

def backtest(a,e,y,target=.10,tc=.0005,borrow=.015,funding=.04,lookback=252,shrink=.2,cap=2.0,rebalance=21):
    ar=a.to_numpy(); er=e.to_numpy(); n=len(a); start=max(252,lookback)
    names=['60_40','EqualWeight','InverseVol','ERC','Budget40_40_20','VolTarget','YieldLowVol','Combined','OverlayOnly','CombinedNoControl']
    W=np.zeros((len(names),ar.shape[1]+er.shape[1])); out=[]; audit=[]; nav=np.ones(len(names)); peak=nav.copy()
    for t in range(start,n):
        cost=np.zeros(len(names))
        if (t-start)%rebalance==0:
            h=ar[t-lookback:t]; s=covariance(h,shrink)
            b=risk_budget(s,BUDGET); rc=contributions(b,s)
            v=risk_budget(s,np.ones(8)); iv=1/np.sqrt(np.diag(s)); iv/=iv.sum()
            lev=min(cap,target/np.sqrt(b@s@b))
            old=W.copy(); W[:]=0
            W[0,:8]=[.4,.15,.05,.3,.1,0,0,0]
            W[1,:8]=1/8; W[2,:8]=iv; W[3,:8]=v; W[4,:8]=b; W[5,:8]=lev*b
            eh=er[t-252:t]; score=pd.Series(y).rank(pct=True).to_numpy()-pd.Series(eh[-63:].std(axis=0)).rank(pct=True).to_numpy()
            selected=np.concatenate([np.where(GROUPS==g)[0][np.argsort(score[GROUPS==g])[-2:]] for g in np.unique(GROUPS)])
            we=np.zeros(36); we[selected]=risk_budget(covariance(eh[:,selected],shrink),np.ones(len(selected)))
            W[6,8:]=we
            signals=overlay(eh,GROUPS); ov=signals.mean(axis=0)
            W[8,8:]=ov
            base=np.r_[.7*lev*b,.3*we+.45*ov]
            gross=np.abs(base).sum()
            base*=min(1,cap/gross)
            W[9]=base
            dd=nav[7]/peak[7]-1
            W[7]=base*(.5 if dd<-.15 else 1)
            cost=tc*np.abs(W-old).sum(axis=1)
            audit.append([a.index[t],lev,np.max(abs(rc-BUDGET)),np.abs(W[7]).sum(),np.abs(W[7]-old[7]).sum(),*b,*rc])
        r=np.r_[ar[t],er[t]]
        grossret=W@r
        # Cash earns zero: positive net exposure above NAV incurs funding; shorts incur borrow.
        financing=(np.maximum(W.sum(axis=1)-1,0)*funding+np.maximum(-W,0).sum(axis=1)*borrow)/252
        net=grossret-cost-financing
        nav*=1+net; peak=np.maximum(peak,nav)
        out.append(net)
        # Drift holdings in NAV units after returns and expenses.
        W=W*(1+r)/(1+net[:,None])
    return pd.DataFrame(out,index=a.index[start:],columns=names),pd.DataFrame(audit,columns=['date','leverage','max_budget_error','combined_gross','combined_turnover']+['w_'+x for x in a.columns]+['rc_'+x for x in a.columns])

def metrics(r):
    n=len(r); nav=(1+r).cumprod(); dd=nav/nav.cummax().clip(lower=1)-1
    return pd.DataFrame({'CAGR':nav.iloc[-1]**(252/n)-1,'Volatility':r.std()*np.sqrt(252),'Sharpe_zero_cash':r.mean()/r.std()*np.sqrt(252),'MaxDrawdown':dd.min(),'ES95_daily':r.apply(lambda x:x.nsmallest(max(1,int(np.ceil(.05*len(x))))).mean()),'WorstDay':r.min()})

def run(seed=42):
    a,e,y,state=synthetic(seed); p=Path('results');p.mkdir(exist_ok=True)
    r,audit=backtest(a,e,y); m=metrics(r);m.to_csv(p/'metrics.csv');r.to_csv(p/'daily_returns.csv');audit.to_csv(p/'rebalance_audit.csv',index=False)
    regimes=[]
    for k,label in enumerate(['Growth','Contraction','Inflation']):
        q=r.loc[state.reindex(r.index)==k]
        tab=metrics(q)[['Volatility','Sharpe_zero_cash']];tab['annualized_mean']=q.mean()*252;tab['days']=len(q);tab['regime']=label;regimes.append(tab)
    pd.concat(regimes).to_csv(p/'regime_attribution.csv')
    rows=[]
    for cost in [0,.0005,.0015]:
        for sh in [.05,.2,.5]:
            q,_=backtest(a,e,y,tc=cost,shrink=sh)
            rows.append({'cost_bps':cost*1e4,'shrink':sh,**metrics(q).loc['Combined'].to_dict()})
    pd.DataFrame(rows).to_csv(p/'sensitivity.csv',index=False)
    # Paired stationary-window bootstrap, overlapping dependence retained within blocks.
    rng=np.random.default_rng(123); diff=r.Combined-r.VolTarget; vals=[]
    for _ in range(1000):
        ids=(rng.integers(0,len(diff),int(np.ceil(len(diff)/21)))[:,None]+np.arange(21))%len(diff)
        vals.append(diff.iloc[ids.ravel()[:len(diff)]].mean()*252)
    pd.DataFrame({'annualized_mean_difference':[diff.mean()*252],'CI_low':[np.quantile(vals,.025)],'CI_high':[np.quantile(vals,.975)]}).to_csv(p/'bootstrap.csv',index=False)
    for title,frame,name in [('Growth of $1 (synthetic)',(1+r).cumprod(),'wealth'),('Drawdown (synthetic)',(1+r).cumprod().pipe(lambda x:x/x.cummax().clip(lower=1)-1),'drawdown'),('Rolling risk contributions',audit.set_index('date').filter(like='rc_'),'risk_contributions')]:
        ax=frame.plot(figsize=(12,6),title=title);ax.grid(alpha=.2);ax.figure.tight_layout();ax.figure.savefig(p/(name+'.png'),dpi=150);plt.close(ax.figure)
    print(m.round(4).to_string())
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--seed',type=int,default=42);run(ap.parse_args().seed)
