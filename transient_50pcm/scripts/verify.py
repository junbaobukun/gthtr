"""Streaming replay of accepted clocks, feedback and the seven BDF equations."""
import csv,sys,json,math,hashlib,re
from collections import deque
from pathlib import Path
d=Path(sys.argv[1]).resolve()
def require(ok,msg):
    if not ok:raise RuntimeError(msg)
def close(a,b,tol=5e-8):
    require(math.isfinite(a) and math.isfinite(b) and abs(a-b)<=tol, f'{a} != {b} at {step}')
def records(name):
    with (d/name).open() as f:
        for rec in csv.DictReader(f):
            row={k:float(v) for k,v in rec.items()}
            require(all(map(math.isfinite,row.values())),name+' nonfinite')
            yield row
c=json.loads((d/'case.json').read_text())
require((d/'exit_code.txt').read_text().strip()=='0','solver failure')
for name,h in c['input_sha256'].items():
    with (d/name).open('rb') as f:require(hashlib.file_digest(f,'sha256').hexdigest()==h,'Changed input '+name)
with (d/'outdta').open('rb') as f:out=f.read(2000000)
require(re.search(rb'Restart record +35918 written at time = +100\.000000 seconds entered',out) and
        b'Problem time reset to 0.0' in out and b'Input processing completed successfully' in out,'Restart not confirmed')
s,p,r=map(records,['solid.csv','micro.csv','relap_exchange.csv'])
step=0
k=c['kinetics']
L=k['generation_s'];b=k['beta_i'];lam=k['lambda_i']
close(L,.000649,1e-15);close(sum(b),.00776,1e-14);close(k['beta_eff'],.00776,1e-14)
close(c['alpha_f_pcm_K'],-4.21);close(c['alpha_g_pcm_K'],-7.60)
P=1.;zold=None;zprev=None;event=None
clocks=diff=0.;peak=1.;max_hold_drift=0.;first=None
# Replay the prior accepted states on an integer grid, independent of the
# solver's floating-point window. Each sample expires once, even for long waits.
lo=[deque() for _ in range(10)]
hi=[deque() for _ in range(10)]
def remember(row):
    for i,value in enumerate(row):
        for queue,sign in ((lo[i],1),(hi[i],-1)):
            while queue and queue[0][0] < step-c['window_ms']:queue.popleft()
            while queue and sign*queue[-1][1] >= sign*value:queue.pop()
            queue.append((step,value))
def stable():
    if step-1<c['window_ms']:return False
    if hi[8][0][1]>1e-5 or hi[9][0][1]>=c['norm_rate_tol']:return False
    return all(hi[j][0][1]-lo[j][0][1]<=(.01 if j<4 else .001*abs(hi[j][-1][1])) for j in range(8))
for step in range(c.get('preflight_steps',c['steps'])+1):
    m=next(s); f=next(r)
    close(m['time'],step*.001);close(f['accepted_s'],m['time']);close(f['scheduled_s']-f['next_dt_s'],m['time'])
    close(f['step'],step);close(m['point_steps'],step*10);close(m['point_time'],m['time'])
    clocks=max(clocks,abs(m['time']-f['accepted_s']))
    if step==0:
        close(m['fuel_mean'],1098.6800105283348,1e-6);close(m['graphite_mean'],999.0118234712346,1e-6)
        for name,v,tol in zip(['Tin_K','Tout_K','Pin_Pa','Pout_Pa','flow_in_kg_s','flow_out_kg_s'],c['initial_fluid'],[.00051,.00051,5.01,5.01,.00501,.00501]):
            close(f[name],v,tol)
    else:
        require(f['accepted_steps']>=1 and 0<f['min_dt_s']<=f['max_dt_s']<=.00100001 and f['gas_min_K']>0 and f['wall_min_K']>0 and f['h_min']>=0,'fluid interface')
        if event is None and step-1>=c['onset_ms'] and stable():event=(step-1)*.001
    close(m['trigger_time'],-1 if event is None else event)
    close(m['power_used'],P,1e-10);close(m['q_used'],P*2.62251524e7,1e-5)
    if event is None:
        max_hold_drift=max(max_hold_drift,abs(m['relative_power']-1.))
        remember([m['fuel_mean'],m['graphite_mean'],f['Tin_K'],f['Tout_K'],f['Pin_Pa'],f['Pout_Pa'],
                       f['flow_in_kg_s'],f['flow_out_kg_s'],abs(m['relative_power']-1.),abs(m['solid_change'])/.001])
    for j in range(1 if step==0 else 10):
        n=0 if not step else 10*(step-1)+j+1
        x=next(p)
        close(x['time'],n*.0001);close(x['microsteps'],n);close(x['point_clock'],x['time'])
        close(x['activation'],-1 if event is None else event)
        for a,fld in [('tf','fuel_mean'),('tg','graphite_mean'),('tf0','fuel_initial'),('tg0','graphite_initial'),('ts','solid_mean')]:
            close(x[a],m[fld],1e-7)
        rf=-4.21*(x['tf']-x['tf0']); rg=-7.60*(x['tg']-x['tg0'])
        ext=0. if event is None else c['pcm']
        close(x['re_pcm'],ext);close(x['rf_pcm'],rf,1e-8);close(x['rg_pcm'],rg,1e-8)
        close(x['rt_pcm'],ext+rf+rg,1e-8)
        if ext and first is None:first=x['time']
        z=[x['power']]+[x['C'+str(q)] for q in range(1,7)]
        if n==0:
            for v,u in zip(z,[1.]+[f/(L*l) for f,l in zip(b,lam)]):close(v,u,1e-9)
        else:
            rhs=[((ext+rf+rg)*1e-5-.00776)*z[0]/L+sum(l*y for l,y in zip(lam,z[1:]))]
            rhs += [f*z[0]/L-l*y for f,l,y in zip(b,lam,z[1:])]
            for q,v in enumerate(z):
                e=(v-zprev[q]-.0001*rhs[q]) if n==1 else (3*v-4*zprev[q]+zold[q]-.0002*rhs[q])
                diff=max(diff,abs(e)/max(abs(v),1.))
            require(diff<1e-7,'point BDF equation mismatch')
        zold,zprev=zprev,z
        peak=max(peak,z[0])
    P=m['relative_power']
    close(P,x['power'],1e-10)
    for a,fld in [('re_pcm','external_pcm'),('rf_pcm','fuel_pcm'),('rg_pcm','graphite_pcm'),('rt_pcm','total_pcm')]:close(x[a],m[fld])
require(all(next(data,None) is None for data in [s,p,r]),'extra output records')
if 'preflight_steps' in c:
    require(event is None and first is None and step<c['onset_ms'],'Premature event')
else:
    require(event is not None or not c['pcm'],'No qualified window; external reactivity was not inserted')
report=dict(status='PREFLIGHT_ONLY' if 'preflight_steps' in c else 'PASS',N=step,point_steps=step*10,gate_accepted_s=event,first_external_sample_s=first,
            peak_power_in_record=peak,hold_max_abs_power_change=max_hold_drift,clock_max_abs_s=clocks,
            scaled_equation_residual=diff,final=m)
(d/'audit.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
