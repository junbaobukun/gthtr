"""Point-only time refinement at the insertion discontinuity. Uses fresh cases."""
from pathlib import Path
import sys, subprocess, json
import numpy as np
from scipy.linalg import expm
from run import U,params,point,require
out=Path(sys.argv[1]).resolve()
out.mkdir(parents=True,exist_ok=False)
k=params('BOC')
b=np.array(k['beta_i'])
lam=np.array(k['lambda_i'])
L=k['generation_s']
A=np.diag(np.r_[(.0015-k['beta_eff'])/L,-lam])
A[0,1:]=lam;A[1:,0]=b/L
ref=(expm(A*.005)@np.r_[1.,b/lam/L])[0]
rows=[]
for us in (100,50,25):
    d=out/f'{us}us';d.mkdir()
    point(d,dict(kinetics=k,steps=10,onset_ms=5,pcm=150.))
    p=d/'kinetics.i'
    s=p.read_text()
    require(s.count('= 0.0001')==2,'Inspect point time controls')
    p.write_text(s.replace('= 0.0001',f'= {us*1.e-6:.12g}'))
    with (d/'log').open('w') as f:
        subprocess.run([str(U.parent.parent/'bird/bird-opt'),'-i',p.name],cwd=d,check=True,stdout=f,stderr=subprocess.STDOUT)
    a=np.genfromtxt(d/'micro.csv',names=True,delimiter=',')
    require(len(a)==10000//us+1,'Output count mismatch')
    value=a['power'][-1]
    err=abs(value-ref)
    if rows:require(err<rows[-1]['abs_error'],'Nondecreasing error')
    rows.append(dict(point_dt_us=us,power=value,exact=ref,abs_error=err,relative_increment_error_pct=100*err/(ref-1)))
(out/'refinement.json').write_text(json.dumps(rows,indent=2))
print(rows)
