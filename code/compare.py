"""Regenerate the aggregate files and descriptive comparisons with manuscript tables 2–4."""
from pathlib import Path
import pandas as pd
p=Path(__file__).resolve().parents[1]/'results'
r=pd.concat([pd.read_csv(p/f'rho_{i}/simulation_rates.csv') for i in range(3)]);d=pd.concat([pd.read_csv(p/f'rho_{i}/simulation_detection.csv') for i in range(2)])
r.to_csv(p/'all_rates.csv',index=False);d.to_csv(p/'all_detection.csv',index=False)
orig=[[7.8,3.1,7.5,.8,11.2,90.3],[8.2,3.3,7.8,1.5,12.4,89.3],[9.2,4.0,8.8,2.8,14.9,86.7],[9.4,4.7,9.3,.8,13.3,94.2],[9.9,5,9.7,1.4,14.5,92.6],[10.9,5.7,10.4,2.7,16.8,89.7],[9.8,5.6,7.4,.8,12.4,93.1],[10.2,5.9,7.4,1.5,13.4,91.7],[11,6.4,7.4,2.8,15.3,87.9]]
metrics=['zc_gt_1_5','zc_gt_2','r1','r5','any','any_athlete']; a=r.query('session_start==21 and session_end==40 and drift==False and reference=="cumulative"');out=[]
for idx,(kind,rho) in enumerate((k,v) for k in ('continuous','moderate','pronounced') for v in (0.,.3,.6)):
 for j,metric in enumerate(metrics):
  z=a[(a.score==kind)&(a.rho==rho)&(a.metric==metric)].iloc[0]
  out.append(dict(score=kind,rho=rho,metric=metric,reported_percent=orig[idx][j],reconstruction_percent=z.percent,difference_pp=z.percent-orig[idx][j],mc_se_pp=z.mc_se_pp))
pd.DataFrame(out).to_csv(p/'compare_manuscript_table2.csv',index=False)
out=[]
for kind,rho,values in [('continuous',0,[20.9,12.3,9.2,7.8,7.3]),('pronounced',.3,[20,14.8,11.7,10.2,9.3]),('moderate',.6,[21.8,16.3,13.3,10.9,9.5])]:
 for (lo,hi),v in zip([(3,5),(6,10),(11,20),(21,40),(41,80)],values):
  z=r[(r.score==kind)&(r.rho==rho)&(~r.drift)&(r.reference=='cumulative')&(r.metric=='zc_gt_1_5')&(r.session_start==lo)&(r.session_end==hi)].iloc[0]
  out.append(dict(score=kind,rho=rho,session_start=lo,session_end=hi,reported_percent=v,reconstruction_percent=z.percent,difference_pp=z.percent-v,mc_se_pp=z.mc_se_pp))
pd.DataFrame(out).to_csv(p/'compare_manuscript_table3.csv',index=False)
original={('continuous',False,'cumulative'):[7.8,7.3,65.8,95.4,99.9],('continuous',False,'window20'):[8.4,8.4,66.3,94.6,99.8],('continuous',True,'cumulative'):[4,1.5,40.5,84.2,98.9],('continuous',True,'window20'):[5.4,5.4,55.1,90.1,99.4],('pronounced',False,'cumulative'):[9.8,9.2,70.7,96.3,99.9],('pronounced',False,'window20'):[10.4,10.4,71.3,95.7,99.8],('pronounced',True,'cumulative'):[5.3,2.3,47.2,88.6,99.4],('pronounced',True,'window20'):[6.9,6.6,61.1,93.5,99.7]}
out=[]
for (kind,drift,ref),vals in original.items():
 for k,(lo,hi) in enumerate([(21,40),(41,80)]):
  z=r[(r.score==kind)&(r.rho==0)&(r.drift==drift)&(r.reference==ref)&(r.metric=='zc_gt_1_5')&(r.session_start==lo)&(r.session_end==hi)].iloc[0]
  out.append(dict(score=kind,drift=drift,reference=ref,metric=f'no_change_{lo}_{hi}',reported_percent=vals[k],reconstruction_percent=z.percent,difference_pp=z.percent-vals[k],mc_se_pp=z.mc_se_pp))
 for k,delta in enumerate([1.,2.,3.]):
  z=d[(d.score==kind)&(d.rho==0)&(d.drift==drift)&(d.reference==ref)&(d.threshold=='fixed')&(d.delta==delta)].iloc[0]
  out.append(dict(score=kind,drift=drift,reference=ref,metric=f'detection_delta_{int(delta)}',reported_percent=vals[k+2],reconstruction_percent=z.percent,difference_pp=z.percent-vals[k+2],mc_se_pp=z.mc_se_pp))
pd.DataFrame(out).to_csv(p/'compare_manuscript_table4.csv',index=False)
for i in [2,3,4]:
 x=pd.read_csv(p/f'compare_manuscript_table{i}.csv');print(f'Table {i}: {len(x)} cells; maximum absolute difference {x.difference_pp.abs().max():.6f} pp')
