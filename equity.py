"""Historical dividend/low-volatility stock sleeve, INR, no simulated returns."""
from pathlib import Path
import numpy as np
import pandas as pd
from fetch_equities import GROUPS,ROOT
from src.model import covariance,risk_budget,contributions
from run import metrics
import matplotlib.pyplot as plt

def load():
    symbols=[s for g in GROUPS.values() for s in g]
    p={};c={};d={};spl={}
    for s in symbols:
        x=pd.read_parquet(ROOT/f'{s}.parquet').sort_index().loc[:'2025-12-31']
        assert x.index.is_unique
        assert (x[['Close','Adj Close']].dropna()>0).all().all()
        assert (x.Dividends.dropna()>=0).all()
        # Drop non-trading rows such as exchange holidays with zero volume.
        x=x.loc[x.Volume>0]
        p[s]=x['Adj Close'];c[s]=x.Close;d[s]=x.Dividends;spl[s]=x['Stock Splits']
    prices=pd.DataFrame(p).dropna();close=pd.DataFrame(c).reindex(prices.index)
    # Aggregate events over calendar days before aligning the trading calendar.
    div=pd.DataFrame({s:z.rolling('365D').sum().reindex(prices.index) for s,z in d.items()})
    yields=div/close
    assert np.isfinite(yields).all().all()
    return prices,yields

def backtest(prices,yields,tc=.0005):
    ret=prices.pct_change(fill_method=None).fillna(0);x=ret.to_numpy()
    y=yields.to_numpy();names=['EqualWeight','AllStockERC','DividendERC','LowVolERC','DividendLowVolERC']
    w=np.zeros((len(names),len(prices.columns)));rows=[];audit=[];nav=np.ones(len(names));groups=np.repeat(np.arange(len(GROUPS)),4)
    for t in range(253,len(prices)):
        cost=np.zeros(len(names))
        if (t-253)%21==0:
            old=w.copy();w[:]=0;w[0]=1/len(groups);h=x[t-252:t];s=covariance(h)
            w[1]=risk_budget(s,np.ones(len(groups)))
            div=y[t-1];vol=h[-63:].std(0)*np.sqrt(252)
            ranks=[pd.Series(div).rank(pct=True).to_numpy(),-pd.Series(vol).rank(pct=True).to_numpy()]
            for row,score in enumerate([ranks[0],ranks[1],ranks[0]+ranks[1]],2):
                selected=np.concatenate([np.where(groups==g)[0][np.argsort(score[groups==g],kind='stable')[-2:]] for g in np.unique(groups)])
                w[row,selected]=risk_budget(s[np.ix_(selected,selected)],np.ones(len(selected)))
                rc=contributions(w[row],s)
                for i in selected:
                    audit.append([prices.index[t],names[row],prices.columns[i],list(GROUPS)[groups[i]],div[i],vol[i],w[row,i],rc[i]])
            cost=tc*np.abs(w-old).sum(1)
        net=w@x[t]-cost;nav*=1+net;rows.append(net);w=w*(1+x[t])/(1+net[:,None])
    return pd.DataFrame(rows,index=prices.index[253:],columns=names),pd.DataFrame(audit,columns=['date','strategy','ticker','sector','trailing_yield','vol63','weight','risk_contribution'])

def run():
    prices,y=load();out,a=backtest(prices,y);p=Path('results/equity');p.mkdir(parents=True,exist_ok=True)
    m=metrics(out);m.to_csv(p/'metrics.csv');out.to_csv(p/'daily_returns.csv');a.to_csv(p/'selection_audit.csv',index=False)
    d=out.DividendLowVolERC-out.AllStockERC;rng=np.random.default_rng(42);samples=[]
    for _ in range(2000):
        ix=(rng.integers(0,len(d),int(np.ceil(len(d)/21)))[:,None]+np.arange(21))%len(d)
        samples.append(d.iloc[ix.ravel()[:len(d)]].mean()*252)
    pd.DataFrame({'difference':[d.mean()*252],'lower':[np.quantile(samples,.025)],'upper':[np.quantile(samples,.975)]}).to_csv(p/'bootstrap.csv',index=False)
    ax=(1+out).cumprod().plot(figsize=(11,5),title='Observed NSE equity sleeve: INR total-return wealth');ax.grid(alpha=.2);ax.figure.tight_layout();ax.figure.savefig(p/'wealth.png',dpi=150);plt.close(ax.figure)
    print('Dates',out.index.min(),out.index.max(),'N',len(out));print(m.round(5));print('CI',np.quantile(samples,[.025,.975]))
if __name__=='__main__':run()
