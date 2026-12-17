"""Run and compare the reference and perturbations, starting from independent copies of the same seed."""
import argparse, csv, json, subprocess, sys
from pathlib import Path
import numpy as np
from run import U,require

def compare(root,names):
    rows=[];summary=[];ref=None
    for name in names:
        d=root/name
        c=json.loads((d/'case.json').read_text())
        audit=json.loads((d/'audit.json').read_text())
        fields=json.loads((d/'volume_check.json').read_text())
        require(audit['status']==fields['status']=='PASS',name+' is unverified')
        s,r=[np.genfromtxt(d/f,delimiter=',',names=True) for f in ('solid.csv','relap_exchange.csv')]
        h=c['onset_ms']
        if ref is None:
            require(c['pcm']==0,'First run must be an unperturbed control')
            ref=(s,r,c)
        else:
            base,fluid,bc=ref
            for key in ['steps','onset_ms','kinetics','historical_s','restart_record','source_rstplt_sha256','app_sha256']:
                require(bc[key]==c[key],key+' mismatch')
            for key in ['fuel_mean','graphite_mean','solid_mean','q_used']:
                np.testing.assert_allclose(s[key][:h+2],base[key][:h+2],atol=1e-7,rtol=0)
            for key in ['Tin_K','Tout_K','Pin_Pa','Pout_Pa','flow_in_kg_s','flow_out_kg_s']:
                np.testing.assert_allclose(r[key][:h+2],fluid[key][:h+2],atol=1e-5,rtol=1e-10)
            require((s['fuel_mean'][h+2]-base['fuel_mean'][h+2])*c['pcm']>0,'No thermal response after transfer')
        for i,(m,f) in enumerate(zip(s,r)):
            rows.append(dict(case=name,historical_plus_local_s=round(100.+m['time'],9),local_ms=i,
                since_step_ms=i-h,phase='hold' if i<=h else ('control' if not c['pcm'] else 'transient'),
                pcm=m['external_pcm'],P_end=m['relative_power'],P_used=m['power_used'],q_W_m3=m['q_used'],
                fuel_K=m['fuel_mean'],graphite_K=m['graphite_mean'],solid_K=m['solid_mean'],
                inlet_K=f['Tin_K'],outlet_K=f['Tout_K'],Pin_Pa=f['Pin_Pa'],Pout_Pa=f['Pout_Pa'],
                flow_in_kg_s=f['flow_in_kg_s'],flow_out_kg_s=f['flow_out_kg_s'],
                point_steps=int(m['point_steps']),relap_steps_in_window=int(f['accepted_steps'])))
        summary.append(dict(case=name,stage=c['kinetics']['stage'],pcm=c['pcm'],hold_ms=h,
            after_ms=c['after_ms'],P_end=s['relative_power'][-1],P_exact=audit['analytic_final_power'],
            dTf_vs_control_K=s['fuel_mean'][-1]-ref[0]['fuel_mean'][-1],
            dTout_vs_control_K=r['Tout_K'][-1]-ref[1]['Tout_K'][-1],
            max_clock_error_s=audit['max_clock_difference_s'],max_volume_error_K=max(x['max_diff_K'] for x in fields['checks']),
            max_discrete_relative_error=audit['max_relative_BE_BDF2_error']))
    with (root/'comparison.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    (root/'summary.json').write_text(json.dumps(summary,indent=2))
    print(json.dumps(summary,indent=2))
def main():
    p=argparse.ArgumentParser()
    p.add_argument('destination',type=Path)
    p.add_argument('--stage',choices=['BOC','MOC','EOC'],default='BOC')
    p.add_argument('--hold-ms',type=int,default=5)
    p.add_argument('--after-ms',type=int,default=5)
    p.add_argument('--ranks',type=int,default=4)
    p.add_argument('--compare-only',action='store_true')
    args=p.parse_args()
    root=args.destination.resolve()
    jobs={'control':0,'step10':10,'step150':150}
    if not args.compare_only:
        root.mkdir(parents=True,exist_ok=False)
        for name,pcm in jobs.items():
            # A failed control stops the series. Each copy also checks its own complete hold.
            subprocess.run([sys.executable,str(U/'scripts/run.py'),str(root/name),
                '--pcm',str(pcm),'--stage',args.stage,'--hold-ms',str(args.hold_ms),
                '--after-ms',str(args.after_ms),'--ranks',str(args.ranks),'--field-interval',str(args.hold_ms)],check=True)
    compare(root,jobs)
if __name__=='__main__':main()
