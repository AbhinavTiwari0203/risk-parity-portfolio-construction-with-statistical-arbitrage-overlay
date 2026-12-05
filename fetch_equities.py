"""Pinned historical NSE snapshots; no API keys or synthetic fallback."""
from pathlib import Path
from urllib.request import urlopen
from concurrent.futures import ThreadPoolExecutor
import hashlib,json
COMMIT='be7951a266fecefaa28d7b8d3be3d22b329ea8a1'
GROUPS={'IT':['TCS','INFY','WIPRO','HCLTECH'],'Banks':['HDFCBANK','SBIN','ICICIBANK','AXISBANK'],'Consumer':['ITC','HINDUNILVR','DABUR','BRITANNIA'],'Energy':['RELIANCE','ONGC','NTPC','POWERGRID'],'Materials':['TATASTEEL','HINDALCO','JSWSTEEL','VEDL']}
ROOT=Path('data/equities')
def fetch(t):
    url=f'https://raw.githubusercontent.com/aswinv90/indian-market-historical-data/{COMMIT}/data/NSE/{t}_NS.parquet'
    with urlopen(url,timeout=45) as f:b=f.read()
    expected=json.loads(Path('docs/equity_manifest.json').read_text())[t]['sha256']
    if hashlib.sha256(b).hexdigest()!=expected: raise RuntimeError(f'Checksum mismatch for {t}')
    (ROOT/f'{t}.parquet').write_bytes(b)
    return t,{'url':url,'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
if __name__=='__main__':
    ROOT.mkdir(parents=True,exist_ok=True)
    with ThreadPoolExecutor(max_workers=8) as ex: m=dict(ex.map(fetch,[x for g in GROUPS.values() for x in g]))
    (ROOT/'manifest.json').write_text(json.dumps(m,indent=2))
    print('Fetched',len(m),'equities')
