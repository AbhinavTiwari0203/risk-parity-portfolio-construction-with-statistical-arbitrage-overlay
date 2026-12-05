"""Fetch the third-party adjusted-close snapshot; verify exact bytes."""
import hashlib
from pathlib import Path
from urllib.request import urlopen
URL='https://raw.githubusercontent.com/manisahni/marketdata/main/daily_adjclose.csv'
SHA='6d05c7a8b7e3cdd03331666c67118d2b27bf1547928c04d6e2dc7d9daa6e53fe'
if __name__=='__main__':
    with urlopen(URL,timeout=60) as response: data=response.read()
    actual=hashlib.sha256(data).hexdigest()
    if actual!=SHA: raise RuntimeError(f'Snapshot changed: {actual}. Review provenance before updating.')
    Path('data').mkdir(exist_ok=True)
    Path('data/market_snapshot.csv').write_bytes(data)
    print('Verified snapshot:',actual)
