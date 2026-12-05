"""Observed ETF experiment: no synthetic data, company yields or event claims."""
from pathlib import Path
import numpy as np
import pandas as pd
from src.model import covariance,risk_budget,contributions,neutral_rank
from run import metrics
import matplotlib.pyplot as plt

def run():
    p=Path('results/empirical');p.mkdir(parents=True,exist_ok=True)
    assets=['SPY','EFA','EEM','IEF','TLT','GLD','DBC','TIP']
    sectors=['XLB','XLE','XLF','XLI','XLK','XLP','XLU','XLV','XLY']
    raw=pd.read_csv('data/market_snapshot.csv',parse_dates=['Date']).set_index('Date').sort_index()
    assert raw.index.is_unique
    prices=raw[assets+sectors].loc[:'2025-12-31'].dropna()
    assert (prices>0).all().all()
    r=prices.pct_change(fill_method=None).dropna(); x=r.to_numpy()
    names=['60_40','EqualWeight','InverseVol','ERC','Budget40_40_20','VolTarget','OverlayOnly','Combined','CombinedNoOverlay','CombinedNoControl']
    b=np.array([.4/3]*3+[.4/2]*2+[.2/3]*3)
    W=np.zeros((len(names),len(r.columns)));nav=np.ones(len(names));peak=nav.copy();rows=[];logs=[];attrib=[]
    for t in range(252,len(r)):
        cost=np.zeros(len(names))
        if (t-252)%21==0:
            h=x[t-252:t];s=covariance(h[:,:8]);w=risk_budget(s,b);v=risk_budget(s,np.ones(8));iv=1/np.sqrt(np.diag(s));iv/=iv.sum()
            lev=min(2,.10/np.sqrt(w@s@w))
            old=W.copy();W[:]=0
            W[0,:8]=[.4,.15,.05,.3,.1,0,0,0];W[1,:8]=1/8;W[2,:8]=iv;W[3,:8]=v;W[4,:8]=w;W[5,:8]=lev*w
            e=h[:,8:];vol=np.maximum(e[-63:].std(0),1e-5);g=np.zeros(len(sectors))
            # Market-neutral in dollar terms only, not beta-neutral.
            sig=np.array([neutral_rank(e[-252:-21].sum(0)/vol,g),neutral_rank(-e[-63:].sum(0)/vol,g),neutral_rank(-e[-5:].sum(0)/vol,g)])
            o=sig.mean(0); W[6,8:]=o
            W[8,:8]=lev*w; W[9]=np.r_[lev*w,.45*o];W[9]*=min(1,2/np.abs(W[9]).sum())
            W[7]=W[9]*(.5 if nav[7]/peak[7]-1<-.15 else 1)
            cost=.0005*np.abs(W-old).sum(1)
            logs.append([r.index[t],lev,*w,*contributions(w,s),np.abs(W[7]).sum(),np.abs(W[7]-old[7]).sum()])
        rf=max(0,raw['^IRX'].asof(r.index[t-1])/100) if '^IRX' in raw else .04
        financing=(np.maximum(W.sum(1)-1,0)*(rf+.005)+np.maximum(-W,0).sum(1)*.015)/252
        assetp=W@x[t];net=assetp-cost-financing
        attrib.append([W[7,:8]@x[t,:8],W[7,8:]@x[t,8:],-cost[7],-financing[7],net[7]])
        nav*=1+net;peak=np.maximum(peak,nav);rows.append(net);W=W*(1+x[t])/(1+net[:,None])
    out=pd.DataFrame(rows,index=r.index[252:],columns=names)
    out.to_csv(p/'daily_returns.csv');m=metrics(out);m.to_csv(p/'metrics.csv')
    pd.DataFrame(logs,columns=['date','leverage']+['w_'+a for a in assets]+['rc_'+a for a in assets]+['gross','turnover']).to_csv(p/'rebalance_audit.csv',index=False)
    pd.DataFrame(attrib,index=out.index,columns=['core','overlay','trading_cost','financing','net']).to_csv(p/'combined_attribution.csv')
    periods={'GFC':('2008-09-01','2009-03-31'),'COVID':('2020-02-19','2020-04-30'),'Inflation shock':('2022-01-01','2022-12-31'),'Post-2019 retrospective':('2020-01-01','2025-12-31')}
    stress=[]
    for label,(lo,hi) in periods.items():
        q=out.loc[lo:hi]; z=metrics(q);z['period']=label;z['total_return']=(1+q).prod()-1;z['days']=len(q);stress.append(z)
    pd.concat(stress).to_csv(p/'stress.csv')
    for title,frame,n in [('Observed ETF backtest: wealth',(1+out).cumprod(),'wealth'),('Observed ETF backtest: drawdown',(1+out).cumprod().pipe(lambda z:z/z.cummax().clip(lower=1)-1),'drawdown')]:
        ax=frame.plot(figsize=(12,6),title=title);ax.grid(alpha=.2);ax.figure.tight_layout();ax.figure.savefig(p/(n+'.png'),dpi=150);plt.close(ax.figure)
    diff=out.Combined-out.VolTarget; rng=np.random.default_rng(42); vals=[]
    for _ in range(2000):
        ids=(rng.integers(0,len(diff),int(np.ceil(len(diff)/21)))[:,None]+np.arange(21))%len(diff)
        vals.append(diff.iloc[ids.ravel()[:len(diff)]].mean()*252)
    pd.DataFrame({'annualized_difference':[diff.mean()*252],'lower':[np.quantile(vals,.025)],'upper':[np.quantile(vals,.975)]}).to_csv(p/'bootstrap.csv',index=False)
    print('Observed sample:',out.index.min(),out.index.max(),len(out));print(m.round(4).to_string())
if __name__=='__main__':run()
