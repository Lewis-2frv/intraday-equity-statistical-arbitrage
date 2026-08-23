#!/usr/bin/env python3
"""Optional production-data adapter for Alpaca historical stock bars.

Requires ALPACA_API_KEY_ID and ALPACA_API_SECRET_KEY. Use `--feed iex` for the
single-exchange feed available to many free accounts, or `--feed sip` when the
account has consolidated SIP historical data access.

CrossImpact's included research sample uses NAS100 as a benchmark. For an
Alpaca-native run, a natural next experiment is QQQ plus a broader equity
universe; keep the benchmark/universe change as a new preregistered experiment.
"""
from __future__ import annotations
import argparse, os, time
from pathlib import Path
import requests
import pandas as pd


def main() -> None:
    p=argparse.ArgumentParser()
    p.add_argument('--symbols', required=True, help='Comma-separated symbols, e.g. AAPL,MSFT,QQQ')
    p.add_argument('--start', required=True, help='ISO timestamp/date')
    p.add_argument('--end', required=True, help='ISO timestamp/date')
    p.add_argument('--feed', choices=['iex','sip'], default='iex')
    p.add_argument('--out', default='data/alpaca_raw')
    args=p.parse_args()
    key=os.environ.get('ALPACA_API_KEY_ID'); secret=os.environ.get('ALPACA_API_SECRET_KEY')
    if not key or not secret: raise SystemExit('Set ALPACA_API_KEY_ID and ALPACA_API_SECRET_KEY')
    symbols=[s.strip().upper() for s in args.symbols.split(',') if s.strip()]
    out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
    headers={'APCA-API-KEY-ID':key,'APCA-API-SECRET-KEY':secret}
    base='https://data.alpaca.markets/v2/stocks/bars'
    params={'symbols':','.join(symbols),'timeframe':'1Min','start':args.start,'end':args.end,'limit':10000,'adjustment':'all','feed':args.feed,'sort':'asc'}
    rows={s:[] for s in symbols}; token=None
    while True:
        if token: params['page_token']=token
        resp=requests.get(base,headers=headers,params=params,timeout=60);resp.raise_for_status();js=resp.json()
        for s,arr in js.get('bars',{}).items(): rows[s].extend(arr)
        token=js.get('next_page_token')
        if not token: break
        time.sleep(0.15)
    for s,arr in rows.items():
        if not arr: print(f'{s}: no bars');continue
        d=pd.DataFrame(arr).rename(columns={'t':'datetime','o':'open','h':'high','l':'low','c':'close','v':'volume'})
        d[['datetime','open','high','low','close','volume']].to_csv(out/f'{s}_1m.csv',index=False)
        print(s,len(d),d.datetime.iloc[0],d.datetime.iloc[-1])

if __name__=='__main__': main()
