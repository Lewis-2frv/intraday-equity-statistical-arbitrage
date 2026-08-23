from pathlib import Path
import pandas as pd
from crossimpact.data import load_symbol

def test_load_symbol_normalizes_time_deduplicates_and_filters_rth(tmp_path:Path):
    idx=pd.to_datetime(['2026-01-05T14:25:00+00:00','2026-01-05T14:30:00+00:00','2026-01-05T14:30:00+00:00','2026-01-05T20:55:00+00:00','2026-01-05T21:00:00+00:00'])
    d=pd.DataFrame({'time':idx,'open':[1,2,2,3,4],'high':[1,2,2,3,4],'low':[1,2,2,3,4],'close':[1,2,2,3,4],'volume':[1]*5});p=tmp_path/'X_1m.csv';d.to_csv(p,index=False);out=load_symbol(p,'America/New_York');local=out.index.tz_convert('America/New_York')
    assert len(out)==2 and list(local.strftime('%H:%M'))==['09:30','15:55']
