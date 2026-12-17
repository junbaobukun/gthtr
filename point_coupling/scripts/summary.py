"""Collect the full-factorial 6 ms interface tests into a per-window table."""
import csv,json,sys
from pathlib import Path
import numpy as np
root=Path(sys.argv[1]).resolve()
cases={'feedback':(150.,1),'zero':(0.,1),'no_feedback':(150.,0),'flat':(0.,0)}
def coeff(t,a):
    if not 400<=t<=1100: raise ValueError(t)
    return np.interp(t,[400.,750.,1100.],a)
fuel=[-3.88,-2.82,-2.06]
graphite=[-1.30,-1.00,-.48]
with (root/'coefficients.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['temperature_K','fuel_pcm_per_K','graphite_pcm_per_K'])
    for t in range(400,1101):
        w.writerow([t,'%.12g'%coeff(t,fuel),'%.12g'%coeff(t,graphite)])
rows=[]
allstates={}
for name,(amplitude,flag) in cases.items():
    d=root/name
    a=json.loads((d/'audit.json').read_text())
    c=json.loads((d/'case.json').read_text())
    v=json.loads((d/'volume_check.json').read_text())
    if (c['pcm'],c['feedback'],c['steps'],c['onset_ms'])!=(amplitude,flag,6,1) or a['status']!='PASS' or v['status']!='PASS':
        raise ValueError('Check case '+name)
    s=np.genfromtxt(d/'solid.csv',delimiter=',',names=True)
    r=np.genfromtxt(d/'relap_exchange.csv',delimiter=',',names=True)
    allstates[name]=s
    for i,x in enumerate(s):
        rows.append(dict(case=name,time_s=x['time'],relap_substeps=int(r['accepted_steps'][i]),
            point_substeps_total=int(x['point_steps']),fuel_K=x['fuel_mean'],graphite_K=x['graphite_mean'],
            solid_K=x['solid_mean'],alpha_f_pcm_K=coeff(x['fuel_mean'],fuel),
            alpha_g_pcm_K=coeff(x['graphite_mean'],graphite),external_pcm=x['external_pcm'],
            applied_fuel_pcm=flag*x['fuel_pcm'],applied_graphite_pcm=flag*x['graphite_pcm'],
            total_pcm=x['total_pcm'],power_used=x['power_used'],q_used_W_m3=x['q_used'],
            power_next=x['relative_power']))
    print(name,'P final',s['relative_power'][-1],'sync error',a['max_clock_difference_s'],
          'kinetics error',a['max_relative_BE_BDF2_error'],'volume error',max(k['max_diff_K'] for k in v['checks']))
np.testing.assert_allclose(allstates['flat']['relative_power'],1,rtol=0,atol=1e-12)
for name,control in [('feedback','zero'),('no_feedback','flat')]:
    a,b=allstates[name],allstates[control]
    np.testing.assert_allclose(a['relative_power'][:2],b['relative_power'][:2],rtol=0,atol=1e-11)
    np.testing.assert_allclose(a['fuel_mean'][:3],b['fuel_mean'][:3],rtol=0,atol=1e-7)
    if not (a['relative_power'][2]>b['relative_power'][2] and a['fuel_mean'][3]>b['fuel_mean'][3]):
        raise ValueError('Expected positive insertion and next-window heating response')
with (root/'comparison.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=rows[0].keys())
    w.writeheader()
    w.writerows(rows)
print('PASS')
