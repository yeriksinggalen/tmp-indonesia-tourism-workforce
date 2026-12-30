#!/usr/bin/env python3
"""Reproduce published accounting estimates from the released transformed aggregate panel.
This is descriptive accounting, not worker trajectories, causal estimation, or microdata.
"""
from pathlib import Path
import pandas as pd,numpy as np
P=Path(__file__).resolve().parents[1]/'data'
A=P/'analysis'
def fail(msg):raise ValueError(msg)
j=pd.read_csv(P/'panel.csv')
assert len(j)==204 and j.geography.nunique()==34 and j.groupby('year').size().eq(34).all()
overlap=sorted(j.year.unique())
assert overlap==list(range(2020,2026))
STABLE=[p for p in j.geography.unique() if p not in ['Papua','Papua Barat']]
assert len(STABLE)==32
assert (j.tourism_all==j.tourism_female+j.tourism_male).all()
assert (j.general_all==j.general_female+j.general_male).all()
def metrics(j):
 for c in ('general_all','general_male','general_female','tourism_all'):
  if (j[c]<=0).any():fail(f'nonpositive denominator: {c}')
 for s in ('all','male','female'):
  if (j[f'tourism_{s}']>j[f'general_{s}']).any():fail(f'tourism counts exceed all employed ({s}); investigate definition and observation dates')
 j=j.copy()
 j['tourism_female_share']=j.tourism_female/j.tourism_all
 j['general_female_share']=j.general_female/j.general_all
 j['female_composition_gap_pp']=100*(j.tourism_female_share-j.general_female_share)
 j['tourism_employment_share']=j.tourism_all/j.general_all
 j['female_share_of_all_female_employment']=j.tourism_female/j.general_female
 j['male_share_of_all_male_employment']=j.tourism_male/j.general_male
 j['sex_specific_tourism_share_gap_pp']=100*(j.female_share_of_all_female_employment-j.male_share_of_all_male_employment)
 return j
def decompose(df,base,end,cohort):
 a=df[df.year==base].set_index('geography');b=df[df.year==end].set_index('geography')
 if set(a.index)!=set(b.index):fail('cohort endpoints differ')
 a,b=a.align(b,join='inner',axis=0)
 r=pd.DataFrame({'geography':a.index,'cohort':cohort,'baseline':base,'endpoint':end,
  'tourism_total_start':a.tourism_all.values,'tourism_total_end':b.tourism_all.values,
  'female_start':a.tourism_female.values,'female_end':b.tourism_female.values,
  'female_share_start':a.tourism_female_share.values,'female_share_end':b.tourism_female_share.values,
  'general_female_share_start':a.general_female_share.values,'general_female_share_end':b.general_female_share.values,
  'composition_gap_start_pp':a.female_composition_gap_pp.values,'composition_gap_end_pp':b.female_composition_gap_pp.values})
 r['delta_female']=r.female_end-r.female_start
 r['delta_tourism_total']=r.tourism_total_end-r.tourism_total_start
 r['scale_component']=r.delta_tourism_total*(r.female_share_start+r.female_share_end)/2
 r['composition_component']=(r.female_share_end-r.female_share_start)*(r.tourism_total_start+r.tourism_total_end)/2
 r['decomposition_residual']=r.delta_female-r.scale_component-r.composition_component
 if r.decomposition_residual.abs().max()>1e-6:fail('decomposition identity not met')
 r['female_share_change_pp']=100*(r.female_share_end-r.female_share_start)
 r['general_female_share_change_pp']=100*(r.general_female_share_end-r.general_female_share_start)
 r['composition_gap_change_pp']=r.composition_gap_end_pp-r.composition_gap_start_pp
 r['total_change_pct']=100*(r.tourism_total_end/r.tourism_total_start-1)
 r['female_change_pct']=np.where(r.female_start>0,100*(r.female_end/r.female_start-1),np.nan)
 return r

j=metrics(j)
groups={'legacy34':j,'stable32':j[j.geography.isin(STABLE)]}
base=2020;end=2025
if not(base in overlap and end in overlap and base<end):fail('baseline/end outside valid years')
agg=[];decs=[];stats=[];mix=[];mix_reg=[]
for cohort,z in groups.items():
 counts=[f'{src}_{sex}' for src in ('general','tourism') for sex in ('all','male','female')]
 v=metrics(z.groupby('year',as_index=False)[counts].sum()).assign(geography=cohort)
 agg.append(v)
 d=decompose(z,base,end,cohort);decs.append(d)
 nd=decompose(v,base,end,cohort)
 agg_d=nd.iloc[0].to_dict()
 agg_d.update({'province_count':z.geography.nunique(),'province_share_rise_n':int((d.female_share_change_pp>0).sum()),'province_gap_rise_n':int((d.composition_gap_change_pp>0).sum()),'median_share_change_pp':float(d.female_share_change_pp.median()),'iqr_share_change_pp':float(d.female_share_change_pp.quantile(.75)-d.female_share_change_pp.quantile(.25)),'median_gap_change_pp':float(d.composition_gap_change_pp.median()),'iqr_gap_change_pp':float(d.composition_gap_change_pp.quantile(.75)-d.composition_gap_change_pp.quantile(.25)),'sum_province_scale_components':float(d.scale_component.sum()),'sum_province_composition_components':float(d.composition_component.sum())})
 stats.append(agg_d)
 # Symmetric national share shift-share identity. Geographic-weight and
 # within-province components are accounting terms, not causal mechanisms.
 comparisons=[(base,end)]+[(a,b) for a,b in zip(overlap,overlap[1:]) if (a,b)!=(base,end)]
 for y0,y1 in comparisons:
  x=z[z.year==y0].set_index('geography').sort_index();y=z[z.year==y1].set_index('geography').sort_index()
  if not x.index.equals(y.index):fail('geography differs in mix decomposition')
  for measure in ['tourism','general']:
   w0=x[f'{measure}_all']/x[f'{measure}_all'].sum();w1=y[f'{measure}_all']/y[f'{measure}_all'].sum()
   s0=x[f'{measure}_female_share'];s1=y[f'{measure}_female_share']
   within=100*(w0+w1)/2*(s1-s0);between=100*(s0+s1)/2*(w1-w0)
   delta=100*((w1*s1).sum()-(w0*s0).sum());res=delta-within.sum()-between.sum()
   if abs(res)>1e-9:fail('national share shift-share identity failed')
   mix.append(dict(cohort=cohort,measure=measure,baseline=y0,endpoint=y1,share_change_pp=delta,within_province_share_component_pp=within.sum(),geography_weight_component_pp=between.sum(),residual_pp=res))
   for prov in x.index:
    mix_reg.append(dict(cohort=cohort,measure=measure,baseline=y0,endpoint=y1,geography=prov,within_province_share_component_pp=within[prov],geography_weight_component_pp=between[prov]))

# Compare published values after recomputing ratios from integer counts, not rounded exported shares.
j_computed=metrics(j)
for c in ['tourism_female_share','general_female_share','female_composition_gap_pp','tourism_employment_share','female_share_of_all_female_employment','male_share_of_all_male_employment','sex_specific_tourism_share_gap_pp']:
    np.testing.assert_allclose(j_computed[c],j[c],rtol=1e-8,atol=1e-8)
def check(computed,file,keys):
    ref=pd.read_csv(A/file);cols=[c for c in computed if c not in keys and pd.api.types.is_numeric_dtype(computed[c])]
    m=computed.merge(ref,on=keys,validate='one_to_one',suffixes=('_actual','_released'))
    assert len(m)==len(ref)==len(computed),(file,len(m))
    for c in cols: np.testing.assert_allclose(m[c+'_actual'],m[c+'_released'],rtol=1e-8,atol=1e-6,equal_nan=True)
    print(file,len(m),'rows reproduced')
check(pd.concat(agg),'cohort-aggregate.csv',['geography','year'])
check(pd.concat(decs),'female-headcount-decomposition.csv',['geography','cohort','baseline','endpoint'])
check(pd.DataFrame(stats),'cohort-decomposition.csv',['geography','cohort','baseline','endpoint'])
check(pd.DataFrame(mix),'geographic-share-decomposition.csv',['cohort','measure','baseline','endpoint'])
check(pd.DataFrame(mix_reg),'geographic-share-components.csv',['cohort','measure','baseline','endpoint','geography'])
print('PASS: exact symmetric accounting decomposition and cohort aggregate reconciliation.')
