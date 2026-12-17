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
    if (d/name).is_file():
        guard(hashlib.sha256((d/name).read_bytes()).hexdigest()==h,'input changed: '+name)
    else: raise FileNotFoundError(name)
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
# The point equations are intentionally independent of every temperature.
eq(p['rf_pcm'],0)
eq(p['rg_pcm'],0)
eq(p['re_pcm'],np.where(p['time']>c['onset_ms']*.001+1.e-12,c['pcm'],0.))
eq(p['rt_pcm'],p['re_pcm'],1.e-8)
eq(s['transition_time'],s['time'])
eq(s['fuel_initial'],1098.6800105283348,1.e-7)
eq(s['graphite_initial'],999.0118234712346,1.e-7)
eq(s['solid_mean'][0],1026.4173548305237,1.e-7)
out=(d/'outdta').read_bytes()[:2000000]
import re
guard(re.search(rb'Restart record +35918 written at time = +100\.000000 seconds entered',out),'wrong restart')
guard(b'Problem time reset to 0.0' in out and b'Input processing completed successfully' in out,'restart rejected')
guard(not c['feedback'],'Temperature feedback should be disabled')
guard('IntegratedTemperatureFeedback' not in (d/'reactivity.i').read_text(),'temperature table active')
saved=slice(0,c['guard_ms']+1)
eq(p['power'][:10*c['guard_ms']+1],1.,1.e-10)
drifts={}
for data,names in [(s,['fuel_mean','graphite_mean','solid_mean']), (r,['Tin_K','Tout_K','Pin_Pa','Pout_Pa','flow_in_kg_s','flow_out_kg_s'])]:
    for name in names:
        drift=float(np.max(np.abs(data[name][saved]-data[name][0])))
        drifts[name]=drift
        lim=.001*abs(data[name][0]) if name.startswith(('P','flow')) else .01
        guard(drift<=lim,'unsteady hold: '+name)
initial=[r[name][0] for name in ['Tin_K','Tout_K','Pin_Pa','Pout_Pa','flow_in_kg_s','flow_out_kg_s']]
guard(np.all(np.abs(np.subtract(initial,c['initial_fluid']))<=[.00051,.00051,5.01,5.01,.00501,.00501]),'bad fluid match')
k0=c['kinetics']
age=k0['generation_s']
total=k0['beta_eff']
beta=np.array(k0['beta_i'])
lam=np.array(k0['lambda_i'])
eq(beta.sum(),total,1.e-15)
eq(beta/total,np.array([.000266,.001491,.001316,.002849,.000896,.000182])/.007,1.e-13)
eq(lam,[.0127,.0317,.115,.311,1.4,3.87])
eq([total,age],{'BOC':[.00776,.000649],'MOC':[.00711,.000670],'EOC':[.00711,.000748]}[k0['stage']],1.e-14)
z=np.column_stack([p['power']]+[p['C'+str(i)] for i in range(1,7)])
u=np.zeros_like(z)
u[0]=np.r_[1,beta/lam/age]
for i in range(1,len(p)):
    A=np.diag(np.r_[(p['rt_pcm'][i]*1.e-5-total)/age,-lam])
    A[0,1:]=lam
    A[1:,0]=beta/age
    k=1 if i==1 else 3
    rhs=u[0] if i==1 else 4*u[i-1]-u[i-2]
    u[i]=np.linalg.solve(k*np.eye(7)-(1 if i==1 else 2)*1.e-4*A,rhs)
err=float(np.max(np.abs(z/u-1)))
guard(err<1.e-7,'kinetics recurrence failed '+str(err))
from scipy.linalg import expm
eq(z[0],u[0],1.e-10)
eq(z[:10*c['guard_ms']+1],np.tile(z[0],(10*c['guard_ms']+1,1)),1e-9)
p_exact=float((expm(A*c['after_ms']*.001)@u[0])[0])
abs_err=abs(p_exact-z[-1,0])
guard(abs_err<=max(1e-9,.02*abs(p_exact-1)),'excessive point step discretization error')
if c['pcm']!=0:
    guard((s['relative_power'][c['onset_ms']+1]-1)*c['pcm']>0,'power did not follow insertion')
    guard((s['q_used'][c['onset_ms']+2]-s['q_used'][0])*c['pcm']>0,'heat source did not change')
report=dict(status='PASS',hold_max_drift=drifts,stage=k0['stage'],restart_s=100,
            external_pcm=c['pcm'],analytic_final_power=p_exact,absolute_power_error=abs_err,
            hold_max_power_error=float(max(abs(s['relative_power'][saved]-1))),solid_steps=N,point_steps=N*10,relap_exchanges=N,
            relap_substeps=r['accepted_steps'][1:].astype(int).tolist(),
            max_clock_difference_s=float(max(abs(s['time']-r['accepted_s']))),
            max_relative_BE_BDF2_error=err,final={k:float(s[k][-1]) for k in s.dtype.names})
(d/'audit.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
