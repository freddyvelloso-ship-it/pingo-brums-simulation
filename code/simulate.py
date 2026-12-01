"""Reconstruction (not recovery) of the November 2026 BRUMS simulation.
No athlete data or production source. F,T,D,A,C,V columns. See README.md.
"""
from pathlib import Path
import argparse, csv, json, math, platform
import numpy as np
import scipy
from scipy.stats import t,norm
OUT=Path(__file__).resolve().parents[1]/'results'
W=np.array([.5,.3,-.2]); D=np.array([-1,-1,-1,-1,-1,1.]); SD=2.5
COR=np.full((6,6),.4); COR[:5,5]=COR[5,:5]=-.3; np.fill_diagonal(COR,1)
CHOL=np.linalg.cholesky(COR)
P={'moderate':[.16,.48,.48,.48,.48],'pronounced':[.35,.80,.87,.87,.87]}
RANGES=[(3,5),(6,10),(11,20),(21,40),(41,80),(20,39),(31,40)]

def observe(lat,kind):
    if kind=='continuous': return 8+SD*lat
    # New explicit assumptions: SD=2.5; round to nearest integer then clip.
    loc=np.r_[.5-SD*norm.ppf(P[kind]),8.]
    return np.clip(np.floor(loc+SD*lat+.5),0,16)

def paths(n,rho,i):
    rng=np.random.Generator(np.random.PCG64(np.random.SeedSequence([20261128,i])))
    a=np.empty((n,80,6)); a[:,0]=rng.standard_normal((n,6))@CHOL.T
    for j in range(1,80): a[:,j]=rho*a[:,j-1]+np.sqrt(1-rho*rho)*(rng.standard_normal((n,6))@CHOL.T)
    return a

def evaluate(x,window=None,floors=True,indices=None):
    # Prefix moments for F,T,V and DTH. Past only; same reference for composite.
    a=np.stack([x[:,:,0],x[:,:,1],x[:,:,5],x[:,:,:5].sum(axis=2)-x[:,:,5]],axis=2)
    N,T,K=a.shape
    # Separate moment streams to avoid allocating a full N*T*K*K tensor.
    sums=np.concatenate([np.zeros((N,1,K)),np.cumsum(a,axis=1)],axis=1)
    squares=np.concatenate([np.zeros((N,1,K)),np.cumsum(a*a,axis=1)],axis=1)
    pairs=[(0,1),(0,2),(1,2)]
    cross=np.stack([np.concatenate([np.zeros((N,1)),np.cumsum(a[:,:,i]*a[:,:,j],axis=1)],axis=1) for i,j in pairs],axis=2)
    out=np.full((N,T,3),np.nan)
    for j in (range(2,T) if indices is None else indices):
        lo=0 if window is None else max(0,j-window); n=j-lo
        S=sums[:,j]-sums[:,lo]; m=S/n
        v=(squares[:,j]-squares[:,lo]-S*S/n)/(n-1); v=np.maximum(v,0.)
        sd=np.sqrt(v); eff=np.maximum(sd,[.8,.8,.8,4.8]) if floors else sd
        z=np.divide(a[:,j]-m,eff,out=np.full_like(m,np.nan),where=eff>0)
        # var(C) = w' Cov(X) w with scale-specific denominators + completion.
        wc=np.divide(W,eff[:,:3],out=np.zeros_like(eff[:,:3]),where=eff[:,:3]>0)
        var=(wc*wc*v[:,:3]).sum(axis=1)
        for p,(i,k) in enumerate(pairs):
            cov=(cross[:,j,p]-cross[:,lo,p]-S[:,i]*S[:,k]/n)/(n-1)
            var+=2*wc[:,i]*wc[:,k]*cov
        if floors: var+=((1-(sd[:,:3]/eff[:,:3])**2)*W**2).sum(axis=1)
        # For small/cancelling values, recompute explicitly to distinguish zero from numerical noise.
        suspect=(var<1e-10)&np.all(eff[:,:3]>0,axis=1)
        if suspect.any():
            idx=np.flatnonzero(suspect)
            r=a[idx,lo:j,:3]-m[idx,None,:3]
            hist=(r*wc[idx,None,:]).sum(axis=2)
            var[idx]=np.var(hist,axis=1,ddof=1)
            if floors: var[idx]+=((1-(sd[idx,:3]/eff[idx,:3])**2)*W**2).sum(axis=1)
            # In bounded data, only flag numerical near-cancellations; preserve denominator uncertainty.
            # Exact symbolic case 51 handled in verify.py, not by an operational tolerance here.
            var[idx]=np.where(var[idx]<=1e-28,np.nan,var[idx])
        computable=np.all(eff[:,:3]>0,axis=1)&(var>0)
        out[:,j,0]=np.divide((z[:,:3]*W).sum(axis=1),np.sqrt(np.maximum(var,0)),out=np.full(N,np.nan),where=computable)
        out[:,j,1]=z[:,3];out[:,j,2]=z[:,2]
    return out

def ratio(k,m):
    k=np.asarray(k,dtype=float);m=np.asarray(m,dtype=float)
    num=k.sum();den=m.sum();p=num/den if den else float('nan')
    se=(k-p*m).std(ddof=1)/(np.sqrt(len(k))*m.mean()) if den and len(k)>1 else float('nan')
    return dict(numerator=int(num),denominator=int(den),percent=100*p,mc_se_pp=100*se)

def write(name,rows):
    if not rows:
        # No detection scenarios were specified for rho=0.60.
        (OUT/name).write_text('score,rho,drift,protocol,reference,delta,threshold,numerator,denominator,percent,mc_se_pp,trajectory_n\n')
        return
    with (OUT/name).open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def main(n, rho_index=None, protocol='v56_floor'):
    global OUT
    if rho_index is not None:
        OUT=OUT / f'rho_{rho_index}'
    OUT.mkdir(parents=True,exist_ok=True); rates=[];det=[];floor_rates=[]
    for i,rho in enumerate((0.,.3,.6)):
        if rho_index is not None and i != rho_index: continue
        latent=paths(n,rho,i)
        for kind in ('continuous','moderate','pronounced'):
            for drift in (False,True):
                trend=(np.minimum(np.arange(80)/60.,1.)[:,None]*D[None,:])[None,:,:] if drift else 0.
                L=latent+trend; x=observe(L,kind)
                if not drift: floor_rates.append(dict(score=kind,rho=rho,**{f'p_zero_{j}':(x[:,:,k]==0).mean() for k,j in enumerate(['F','T','D','A','C','V'])}))
                for floor_name,floors in [('v56_floor',True),('ufg_brums_no_floor',False)]:
                    if protocol != 'both' and protocol != floor_name: continue
                    for ref,win in [('cumulative',None),('window20',20)]:
                        res=evaluate(x,win,floors);zc,zd,zv=res[:,:,0],res[:,:,1],res[:,:,2]
                        valid=np.isfinite(zc); r1=zd>1.5;local5=(zv< -1)&(zd<1);r5=np.zeros_like(local5);r5[:,1:]=local5[:,1:]&local5[:,:-1]
                        union=(zc>1.5)|r1|r5
                        prior=np.arange(80);prior=prior if win is None else np.minimum(prior,win);pp=prior[2:]
                        c1=np.full(80,np.nan);c2=c1.copy();c1[2:]=np.sqrt(1+1/pp)*t.isf(norm.sf(1.5),pp-1);c2[2:]=np.sqrt(1+1/pp)*t.isf(norm.sf(2),pp-1)
                        for lo,hi in RANGES:
                            sl=slice(lo-1,hi); full=np.full(n,hi-lo+1); dv=valid[:,sl].sum(1)
                            for metric,event,den in [('zc_gt_1_5',zc>1.5,dv),('zc_gt_2',zc>2,dv),('r1',r1,full),('r5',r5,full),('any',union,full),('any_athlete',union,np.ones(n)),('zc_gt_cal1',zc>c1,dv),('zc_gt_cal2',zc>c2,dv),('zc_uncomputable',~valid,full)]:
                                k=event[:,sl].any(1) if metric=='any_athlete' else event[:,sl].sum(1)
                                rates.append(dict(score=kind,rho=rho,drift=drift,protocol=floor_name,reference=ref,session_start=lo,session_end=hi,metric=metric,**ratio(k,den),trajectory_n=n))
                        if kind in ('continuous','pronounced') and rho in (0.,.3):
                            for delta in (1.,2.,3.):
                                # Reuse the same latent paths. Deterioration enters only sessions 41–43.
                                L2=L[:,:43].copy();L2[:,40:43]+=np.array([delta,delta/2,0,0,0,-delta/2])
                                z=evaluate(observe(L2,kind),win,floors,indices=range(40,43))[:,40:43,0];ev=np.isfinite(z).any(1)
                                for rule,cut in [('fixed',1.5),('calibrated',c1[40:43])]:
                                    det.append(dict(score=kind,rho=rho,drift=drift,protocol=floor_name,reference=ref,delta=delta,threshold=rule,**ratio((z>cut).any(1),ev),trajectory_n=n))
                        print(rho,kind,drift,floor_name,ref,flush=True)
    write('simulation_rates.csv',rates);write('simulation_detection.csv',det);write('realized_floor_rates.csv',floor_rates)
    (OUT/'run_manifest.json').write_text(json.dumps(dict(status='new independent reconstruction, not original simulation',n_per_cell=n,rho_index=rho_index,protocol=protocol,sessions=80,seed='SeedSequence([20261128, rho_index])',generator='PCG64',numpy=np.__version__,scipy=scipy.__version__,python=platform.python_version(),scale_sd=2.5,rounding='floor(x+0.5), then clip [0,16]',drift='min((session-1)/60,1) * D',near_cancellation='var <=1e-28 after explicit recentering -> unavailable; exact case 51 in verify.py',scope='BRUMS pathway only; UFG no-floor variant exploratory, not full protocol; no Coach simulation or app validation'),indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--n',type=int,default=20000);p.add_argument('--rho-index',type=int,choices=[0,1,2]);p.add_argument('--protocol',choices=['v56_floor','ufg_brums_no_floor','both'],default='v56_floor');args=p.parse_args();main(args.n,args.rho_index,args.protocol)
