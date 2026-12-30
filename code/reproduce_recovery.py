#!/usr/bin/env python3
"""Reproduce 2018–25 total-count recovery and harmonised sensitivity from derived counts."""
from pathlib import Path
import pandas as pd,numpy as np
P=Path(__file__).resolve().parents[1]/'data/analysis'
h=pd.read_csv(P/'total-employment-2018-2025.csv')
assert len(h)==272 and h.groupby('year').size().eq(34).all()
STABLE=[p for p in h.geography.unique() if p not in ['Papua','Papua Barat']]
assert len(STABLE)==32
cohorts={'legacy34':h,'stable32':h[h.geography.isin(STABLE)]}
annual=[];endpoints=[];provwide=[]
for c,z in cohorts.items():
 a=z.groupby('year',as_index=False).tourism_total.sum()
 baseline=int(a.loc[a.year==2019,'tourism_total'].iloc[0])
 a['cohort']=c;a['index_2019_100']=100*a.tourism_total/baseline
 a['change_from_2019_pct']=a.index_2019_100-100
 a['change_from_previous_year_pct']=100*a.tourism_total.pct_change()
 annual.append(a)
 w=z.pivot(index='geography',columns='year',values='tourism_total')
 r=pd.DataFrame({'geography':w.index,'cohort':c,'total_2019':w[2019].values,'total_2020':w[2020].values,'total_2025':w[2025].values})
 r['shock_2020_vs_2019_pct']=100*(r.total_2020/r.total_2019-1)
 r['endpoint_2025_vs_2019_pct']=100*(r.total_2025/r.total_2019-1)
 r['change_2025_vs_2020_pct']=100*(r.total_2025/r.total_2020-1)
 r['first_post2019_year_at_or_above_2019']=[next((y for y in range(2020,2026) if row[y]>=row[2019]),None) for _,row in w.iterrows()]
 provwide.append(r)
 endpoints.append(dict(cohort=c,provinces=len(r),below_2019_in_2020=int((r.total_2020<r.total_2019).sum()),at_or_above_2019_in_2025=int((r.total_2025>=r.total_2019).sum()),median_2020_vs2019_pct=r.shock_2020_vs_2019_pct.median(),median_2025_vs2019_pct=r.endpoint_2025_vs_2019_pct.median(),iqr_2025_vs2019_pct=r.endpoint_2025_vs_2019_pct.quantile(.75)-r.endpoint_2025_vs_2019_pct.quantile(.25)))

def check(computed,file,keys):
    ref=pd.read_csv(P/file);cols=[c for c in computed if c not in keys and pd.api.types.is_numeric_dtype(computed[c])]
    m=computed.merge(ref,on=keys,validate='one_to_one',suffixes=('_actual','_released'))
    assert len(m)==len(ref)==len(computed)
    for c in cols:np.testing.assert_allclose(m[c+'_actual'],m[c+'_released'],rtol=1e-8,atol=1e-8,equal_nan=True)
    print(file,len(m),'rows reproduced')
check(pd.concat(annual),'annual-cohorts.csv',['cohort','year'])
check(pd.concat(provwide),'provincial-recovery-cohorts.csv',['geography','cohort'])
check(pd.DataFrame(endpoints),'recovery-heterogeneity.csv',['cohort'])
s=pd.read_csv(P/'national-subsector-composition.csv')
assert s.groupby('year').size().eq(12).all()
np.testing.assert_array_equal(s.groupby('year').tourism_total.sum(),h.groupby('year').tourism_total.sum())
np.testing.assert_allclose(s.groupby('year').workforce_share.sum(),1)
print('PASS: 272 counts, 34 regions, stable-32 sensitivity, all 12 national subsectors reconciled.')
