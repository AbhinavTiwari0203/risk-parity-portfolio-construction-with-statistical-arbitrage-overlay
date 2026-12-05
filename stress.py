from pathlib import Path
import pandas as pd
from run import metrics
if __name__=='__main__':
    for name in ['statarb','equity']:
        p=Path('results')/name
        r=pd.read_csv(p/'daily_returns.csv',index_col=0,parse_dates=True)
        rows=[]
        for label,lo,hi in [('GFC','2008-09-01','2009-03-31'),('COVID','2020-02-19','2020-04-30'),('Inflation shock','2022-01-01','2022-12-31'),('Post-2019 retrospective','2020-01-01','2025-12-31')]:
            q=r.loc[lo:hi];m=metrics(q);m['period']=label;m['total_return']=(1+q).prod()-1;m['days']=len(q);rows.append(m)
        pd.concat(rows).to_csv(p/'stress.csv')
