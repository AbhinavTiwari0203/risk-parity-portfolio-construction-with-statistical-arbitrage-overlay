"""Daily trading of monthly refitted cointegration pairs; USD ETF experiment."""
from pathlib import Path
import numpy as np
import pandas as pd
from src.model import covariance,risk_budget
from src.pairs import fit_candidates,next_position
from run import metrics
import matplotlib.pyplot as plt

ASSETS=['SPY','EFA','EEM','IEF','TLT','GLD','DBC','TIP']
EXTRA=['IWM','QQQ','XLP','XLU','XLV','XLY','XLI','XLB','XLF','XLK','XLE','HYG','LQD','SHY','VNQ']
PAIR_NAMES=[('SPY','QQQ'),('SPY','IWM'),('EFA','EEM'),('IEF','TLT'),('XLP','XLU'),('XLP','XLV'),('XLY','XLI'),('XLB','XLI'),('XLF','XLK'),('HYG','LQD'),('TLT','TIP'),('VNQ','XLU')]
B=np.array([.4/3]*3+[.4/2]*2+[.2/3]*3)

def backtest(prices,rf,qmax=.10,overlay_scale=.45,tc=.0005,lookback=252):
    columns=list(prices); idx={k:i for i,k in enumerate(columns)}
    candidates=[(idx[a],idx[b]) for a,b in PAIR_NAMES]
    logs=np.log(prices.to_numpy());r=prices.pct_change(fill_method=None).fillna(0).to_numpy()
    names=['60_40','ERC','RiskBudget','VolTarget','PairsOnly','Combined','CombinedNoControl']
    n=len(columns);w=np.zeros((len(names),n));nav=np.ones(len(names));peak=nav.copy()
    rows=[];fits=[];signals=[];attribution=[]
    selected=[];pos={};ages={};base=np.zeros(n);core=np.zeros(n);core_erc=np.zeros(n)
    for t in range(lookback+1,len(prices)):
        reb=(t-lookback-1)%21==0
        if reb:
            s=covariance(r[t-lookback:t,:8]);b=risk_budget(s,B);v=risk_budget(s,np.ones(8))
            lev=min(2,.10/np.sqrt(b@s@b));base[:8]=b;core[:8]=lev*b;core_erc[:8]=v
            models,selected=fit_candidates(logs[t-lookback:t],candidates,qmax)
            pos={};ages={}
            for m in models: fits.append([prices.index[t],columns[m.i],columns[m.j],m.alpha,m.beta,m.p,m.q,m.adf,m.half,m.mu,m.sd,int(m in selected)])
        old=w.copy();target=w.copy()
        if reb:
            target[0]=0;target[0,:8]=[.4,.15,.05,.3,.1,0,0,0]
            target[1]=core_erc;target[2]=base;target[3]=core
        overlay=np.zeros(n)
        for m in selected:
            key=(m.i,m.j);z=m.z(logs[t-1]);p=next_position(z,pos.get(key,0),ages.get(key,0),m.half)
            ages[key]=ages.get(key,0)+1 if p else 0;pos[key]=p
            overlay+=m.weights(p,n)/max(len(selected),1)
            signals.append([prices.index[t],columns[m.i],columns[m.j],z,p,ages[key]])
        # Pairs notional reset daily. Core holdings retain drift by referencing standalone core.
        target[4]=overlay
        combined=target[3]+overlay_scale*overlay
        combined*=min(1,2/max(np.abs(combined).sum(),1e-12))
        target[6]=combined;target[5]=combined*(.5 if nav[5]/peak[5]-1<-.15 else 1)
        cost=tc*np.abs(target-old).sum(1)
        funding_rate=rf.iloc[t-1]+.005
        funding=(np.maximum(target.sum(1)-1,0)*funding_rate+np.maximum(-target,0).sum(1)*.015)/252
        gross=target@r[t];net=gross-cost-funding
        attribution.append([gross[5],-cost[5],-funding[5],net[5],np.abs(target[5]).sum(),target[5].sum(),len(selected),sum(p!=0 for p in pos.values())])
        rows.append(net);nav*=1+net;peak=np.maximum(peak,nav);w=target*(1+r[t])/(1+net[:,None])
    dates=prices.index[lookback+1:]
    return (pd.DataFrame(rows,index=dates,columns=names),
            pd.DataFrame(fits,columns=['date','first','second','intercept','beta','eg_p','bh_q','adf_stat','half_life','spread_mean','spread_sd','selected']),
            pd.DataFrame(signals,columns=['date','first','second','z','position','age']),
            pd.DataFrame(attribution,index=dates,columns=['gross_return','trading_cost','financing','net','gross_exposure','net_exposure','eligible_pairs','active_pairs']))

def run():
    raw=pd.read_csv('data/market_snapshot.csv',parse_dates=['Date']).set_index('Date').sort_index()
    prices=raw[ASSETS+EXTRA].loc[:'2025-12-31'].dropna();assert (prices>0).all().all()
    rf=raw['^IRX'].reindex(prices.index).ffill().fillna(0).clip(lower=0)/100
    p=Path('results/statarb');p.mkdir(parents=True,exist_ok=True)
    out,f,s,a=backtest(prices,rf);m=metrics(out);m.to_csv(p/'metrics.csv');out.to_csv(p/'daily_returns.csv');f.to_csv(p/'pair_fits.csv',index=False);s.to_csv(p/'signals.csv',index=False);a.to_csv(p/'attribution.csv')
    d=out.Combined-out.VolTarget;rng=np.random.default_rng(123);values=[]
    for _ in range(2000):
        ids=(rng.integers(0,len(d),int(np.ceil(len(d)/21)))[:,None]+np.arange(21))%len(d)
        values.append(d.iloc[ids.ravel()[:len(d)]].mean()*252)
    pd.DataFrame({'difference':[d.mean()*252],'lower':[np.quantile(values,.025)],'upper':[np.quantile(values,.975)]}).to_csv(p/'bootstrap.csv',index=False)
    for title,frame,name in [('Cointegration overlay: historical USD ETF wealth',(1+out).cumprod(),'wealth'),('Combined strategy active pair count',a[['eligible_pairs','active_pairs']],'active_pairs')]:
        ax=frame.plot(figsize=(11,5),title=title);ax.grid(alpha=.2);ax.figure.tight_layout();ax.figure.savefig(p/(name+'.png'),dpi=150);plt.close(ax.figure)
    print('Dates',out.index.min(),out.index.max(),'N',len(out));print(m.round(5));print('Selected fits',f.selected.sum(),'of',len(f),'active days',sum(a.active_pairs>0));print('CI',np.quantile(values,[.025,.975]))
if __name__=='__main__':run()
