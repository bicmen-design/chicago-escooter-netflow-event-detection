"""Reviewer comment 13: critical-event prevalence under historical vs same-year thresholds.
Run from the project root: python scripts/revision_event_rates.py"""
import pandas as pd, numpy as np
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
TABLES = ROOT / "outputs" / "tables"
FIGURES = ROOT / "outputs" / "figures"
FIGURES.mkdir(parents=True, exist_ok=True); TABLES.mkdir(parents=True, exist_ok=True)
panel=pd.read_parquet(PROCESSED / 'chicago_community_hourly_flow.parquet')
panel['year']=panel.datetime.dt.year
val=pd.read_parquet(PROCESSED / 'netflow_validation_predictions_2024.parquet')[['datetime','community_area','net_flow']]
test=pd.read_parquet(PROCESSED / 'netflow_test_predictions_2025.parquet')[['datetime','community_area','net_flow']]
Q={'Q80':.8,'Q90':.9,'Q95':.95}
def thr(df): return df.groupby('community_area').abs_imbalance.quantile(list(Q.values())).unstack().set_axis(list(Q),axis=1)
th={'hist24':thr(panel[panel.year.isin([2022,2023])]),'hist25':thr(panel[panel.year.isin([2022,2023,2024])]),
    'same24':thr(panel[panel.year==2024]),'same25':thr(panel[panel.year==2025])}
rows=[]
for name,df,h,s in [('Validation 2024',val,'hist24','same24'),('Test 2025',test,'hist25','same25')]:
    a=df.net_flow.abs().values; ca=df.community_area.values
    for q in Q:
        th_h=th[h][q].reindex(ca).values; th_s=th[s][q].reindex(ca).values
        ev=a>th_h
        rows.append(dict(split=name,q=q,
          rate_hist=100*ev.mean(),
          rate_samey_strict=100*(a>th_s).mean(),
          rate_samey_ge=100*(a>=th_s).mean(),
          mean_tau_hist=th[h][q].mean(), mean_tau_same=th[s][q].mean(),
          n_areas_tau0=int((th[h][q]==0).sum()),
          share_events_from_tau0=100*ev[th_h==0].sum()/ev.sum(),
          n_areas_tau_increase=int((th[s][q]>th[h][q]).sum())))
r=pd.DataFrame(rows); print(r.round(2).to_string())
# per-area exceedance in test, relation to growth
t=test.copy(); t['tau']=th['hist25']['Q90'].reindex(t.community_area).values; t['ev']=t.net_flow.abs()>t.tau
pa=t.groupby('community_area').ev.mean()*100
hd=panel[panel.year<=2024].groupby('community_area').demand.mean(); td=panel[panel.year==2025].groupby('community_area').demand.mean()
g=(td/hd); print('per-area Q90 test rate: min %.1f med %.1f max %.1f'%(pa.min(),pa.median(),pa.max()))
print('areas with rate>10%%: %d/77'%(pa>10).sum())
print('Spearman(area demand growth ratio, area event rate)=%.3f'%pa.corr(g.reindex(pa.index),method='spearman'))
# monthly test rate
print((t.groupby(t.datetime.dt.month).ev.mean()*100).round(1).to_string())
# also: share of hist sample that was 2022-23 (low activity)
for y in [2022,2023,2024]: print(y,(panel.year==y).sum())
r.to_csv(TABLES / 'revision_event_rates.csv',index=False)
pd.DataFrame({'event_rate_2025_pct':pa,'demand_growth_ratio':g.reindex(pa.index),'tau_hist':th['hist25']['Q90'],'tau_2025':th['same25']['Q90']}).to_csv(TABLES / 'revision_event_rates_by_area.csv')
