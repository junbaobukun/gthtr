"""Audit a finished exchange trace, including all seven discrete kinetics equations."""
import json,sys,hashlib
from pathlib import Path
import numpy as np
d=Path(sys.argv[1]).resolve()
def guard(ok,msg):
    if not ok: raise RuntimeError(msg)
def csv(name):
    x=np.genfromtxt(d/name,delimiter=',',names=True,ndmin=1)
    guard(all(np.isfinite(x[n]).all() for n in x.dtype.names),name+' has nonfinite data')
    return x
def eq(x,y,tol=1e-10):
    np.testing.assert_allclose(x,y,rtol=0,atol=tol)
c=json.loads((d/'case.json').read_text())
guard((d/'exit_code.txt').read_text().strip()=='0','solver exit')
for name,h in c['input_sha256'].items():
    if (d/name).exists():
        guard(hashlib.sha256((d/name).read_bytes()).hexdigest()==h,'input changed: '+name)
N=c['steps']
s=csv('solid.csv')
p=csv('micro.csv')
r=csv('relap_exchange.csv')
guard((len(s),len(p),len(r))==(N+1,10*N+1,N+1),'unexpected numbers of outputs')
eq(s['time'],np.arange(N+1)*.001)
eq(p['time'],np.arange(10*N+1)*.0001)
eq(r['step'],np.arange(N+1))
eq(r['accepted_s'],s['time'])
eq(r['scheduled_s']-r['next_dt_s'],s['time'])
eq(p['microsteps'],np.arange(10*N+1))
eq(s['point_steps'],r['step']*10)
eq(s['point_time'],s['time'])
eq(p['point_clock'],p['time'])
guard(np.all(r['accepted_steps'][1:]>=1) and np.all(r['min_dt_s'][1:]>0) and np.all(r['max_dt_s'][1:]<=.0010000001),'RELAP time interval')
guard(np.all(r['wall_min_K'][1:]>0) and np.all(r['gas_min_K']>0) and np.all(r['h_min']>=0),'Invalid thermal interface')
eq(s['power_used'][1:],s['relative_power'][:-1])
eq(s['q_used'],2.62251524e7*s['power_used'],1e-6)
eq(s['relative_power'],p['power'][::10])
eq(s['fuel_initial'],s['fuel_mean'][0])
eq(s['graphite_initial'],s['graphite_mean'][0])
for key,src in [('tf','fuel_mean'),('tg','graphite_mean'),('ts','solid_mean'),('tf0','fuel_initial'),('tg0','graphite_initial')]:
    eq(p[key][1:],np.repeat(s[src][1:],10))
for key,src in [('re_pcm','external_pcm'),('rt_pcm','total_pcm'),('rf_pcm','fuel_pcm'),('rg_pcm','graphite_pcm')]:
    eq(p[key][::10],s[src])
# Independent piecewise quadrature, with interior breakpoints included.
def area(T,T0,coeff):
    lo,hi=sorted((T,T0))
    guard(lo>=400 and hi<=1100,'mean outside supplied table')
    x=[lo]+([750.] if lo<750<hi else [])+[hi]
    y=np.interp(x,[400,750,1100],coeff)
    return np.sign(T-T0)*sum((v-u)*(a+b)/2 for u,v,a,b in zip(x,x[1:],y,y[1:]))
for x,y,key,coef in [('tf','tf0','rf_pcm',[-3.88,-2.82,-2.06]),('tg','tg0','rg_pcm',[-1.30,-1,-.48])]:
    eq(p[key],[area(T,T0,coef) for T,T0 in zip(p[x],p[y])],1e-8)
eq(p['re_pcm'],np.where(p['time']>c['onset_ms']*.001+1.e-12,c['pcm'],0.))
eq(p['rt_pcm'],p['re_pcm']+c['feedback']*(p['rf_pcm']+p['rg_pcm']),1.e-8)
lam=np.array([.0127,.0317,.115,.311,1.4,3.87])
beta=np.array([.000266,.001491,.001316,.002849,.000896,.000182])
age=2.e-5
z=np.column_stack([p['power']]+[p['C'+str(i)] for i in range(1,7)])
u=np.zeros_like(z)
u[0]=np.r_[1,beta/lam/age]
for i in range(1,len(p)):
    A=np.diag(np.r_[(p['rt_pcm'][i]*1.e-5-.007)/age,-lam])
    A[0,1:]=lam
    A[1:,0]=beta/age
    k=1 if i==1 else 3
    rhs=u[0] if i==1 else 4*u[i-1]-u[i-2]
    u[i]=np.linalg.solve(k*np.eye(7)-(1 if i==1 else 2)*1.e-4*A,rhs)
err=float(np.max(np.abs(z/u-1)))
guard(err<1.e-7,'kinetics recurrence failed '+str(err))
report=dict(status='PASS',solid_steps=N,point_steps=N*10,relap_exchanges=N,
            relap_substeps=r['accepted_steps'][1:].astype(int).tolist(),
            max_clock_difference_s=float(max(abs(s['time']-r['accepted_s']))),
            max_relative_BE_BDF2_error=err,final={k:float(s[k][-1]) for k in s.dtype.names})
(d/'audit.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
