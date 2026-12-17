"""Standalone birdApp checks. No thermal solve and no RELAP execution."""
import argparse, json, subprocess
from pathlib import Path
import numpy as np
from scipy.linalg import expm
from run import U, params, point, require

def main(out):
    out.mkdir(parents=True,exist_ok=False)
    records=[]
    for stage,total,age in [('BOC',.00776,.000649),('MOC',.00711,.000670),('EOC',.00711,.000748)]:
        for pcm in [0.,10.,150.]:
            k=params(stage)
            require(k['generation_s']==age and k['beta_eff']==total,'Table mismatch')
            d=out/f'{stage}_{int(pcm)}'
            d.mkdir()
            point(d,dict(steps=10,onset_ms=5,pcm=pcm,kinetics=k))
            with (d/'run.log').open('w') as log:
                subprocess.run([str(U.parent.parent/'bird/bird-opt'),'-i','kinetics.i','--color','off'],cwd=d,check=True,stdout=log,stderr=subprocess.STDOUT)
            a=np.genfromtxt(d/'micro.csv',names=True,delimiter=',')
            require(len(a)==101,'Short trace')
            np.testing.assert_allclose(a['time'],np.arange(101)*.0001,rtol=0,atol=1.e-12)
            np.testing.assert_allclose(a['power'][:51],1,rtol=0,atol=1e-11)
            np.testing.assert_allclose(a['rt_pcm'],np.where(np.arange(101)>50,pcm,0.),atol=1e-11,rtol=0)
            b=np.array(k['beta_i']);l=np.array(k['lambda_i'])
            require(abs(b.sum()-total)<1.e-14,'Precursor shares')
            y=np.r_[1.,b/(l*age)]
            z=np.column_stack([a['power']]+[a[f'C{j}'] for j in range(1,7)])
            np.testing.assert_allclose(z[:51],np.tile(y,(51,1)),atol=1e-10,rtol=0)
            if pcm==0:np.testing.assert_allclose(z,np.tile(y,(101,1)),atol=1e-10,rtol=0)
            A=np.diag(np.r_[(pcm*1.e-5-total)/age,-l])
            A[0,1:]=l; A[1:,0]=b/age
            exact=(expm(.005*A)@y)[0]
            err=abs(exact-z[-1,0])
            require(err<max(1e-10,.02*abs(exact-1)),'Excessive step-response error')
            records.append(dict(stage=stage,pcm=pcm,beta_eff=total,generation_s=age,power=z[-1,0],exact=exact,abs_error=err))
            print(stage,pcm,z[-1,0],exact,flush=True)
    (out/'stage_tests.json').write_text(json.dumps(dict(status='PASS',mode='standalone birdApp',cases=records),indent=2))
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('directory',type=Path)
    main(parser.parse_args().directory.resolve())
