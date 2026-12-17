"""Restore the verified historical 100-s state. A fresh directory is mandatory."""
import argparse, hashlib, json, os, shutil, subprocess, sys
from pathlib import Path
import numpy as np

U=Path(__file__).resolve().parents[1]
G=U.parent
S=G/'problems'
I=U/'inputs'
T=U/'state'
APP=U/'build/gthtr/gthtr-opt'

def digest(path):
    with path.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def require(ok,msg):
    if not ok: raise RuntimeError(msg)
def change(s,a,b):
    require(s.count(a)==1,'Unexpected template: '+repr(a))
    return s.replace(a,b)
def history():
    files={'solid_100s.e':'9d5978aacca26673754941e1fdcc1d60f867ed7abb3fa736613403ac656e74d5',
           'solid_history.csv':'43db6f3256aac90d25cc2fec64de53d1f35a5e5b461c02b54240401c7f9ac4b0',
           'relap_history.csv':'cdf8a712c388ec6eade3b989b87745cb10fcf3728b5e8d84708ea9081c7431b3'}
    for name,h in files.items():require(digest(T/name)==h,'Revalidate historical state: '+name)
    a,b=[np.genfromtxt(T/(k+'_history.csv'),names=True,delimiter=',') for k in ['solid','relap']]
    a=a[(a['time_s']>=90)&(a['time_s']<=100)]
    b=b[(b['time_s']>=90)&(b['time_s']<=100)]
    require(len(a)==11 and len(b)==51,'Incomplete historical window')
    require(a['max_node_range_10s_K'][-1]<=.01,'Historical solid not steady')
    keys=['T_in_K','T_out_K','p_in_Pa','p_out_Pa','flow_in_kg_s','flow_out_kg_s']
    for k in keys:require(np.ptp(b[k])<=(.01 if k.startswith('T') else abs(b[k][-1])*.001),'Unsteady historical '+k)
    return [float(b[k][-1]) for k in keys]
def params(stage):
    data=json.loads((I/'kinetics.json').read_text())
    core=data['uranium'][stage]
    beta=core['beta_eff']
    age=core['prompt_lifetime_s']/data['initial_keff']
    b=np.array(data['bird_beta']);l=np.array(data['bird_lambda_per_s'])
    require(data['initial_keff']==1 and len(b)==len(l)==6 and np.all(b>0) and np.all(l>0) and 0<beta<1 and age>0,'Invalid equilibrium')
    b=b*beta/b.sum()
    b[-1]=beta-sum(b[:-1])
    return dict(stage=stage,beta_eff=beta,generation_s=age,beta_i=b.tolist(),lambda_i=l.tolist(),C0=(b/l/age).tolist(),source=data['source'],group_model=data['group_model'])
def point(d,c):
    k=c['kinetics']; v={'power0':1,'stop_s':c['steps']*.001,'age':k['generation_s'],'beta':k['beta_eff']}
    for i in range(6):
        v['beta'+str(i+1)]=k['beta_i'][i]
        v['lambda'+str(i+1)]=k['lambda_i'][i]
    header=''.join(f'{name} = {value:.17g}\n' for name,value in v.items())
    (d/'kinetics.i').write_text(header+(I/'kinetics_base.i').read_text())
    reactivity=(I/'reactivity.template').read_text().replace('@ONSET@',str(c['onset_ms']/1000)).replace('@PCM@',str(c['pcm']))
    (d/'reactivity.i').write_text(reactivity)
def prepare(a):
    d=a.destination.resolve()
    require(a.hold_ms>=1 and a.after_ms>=2 and a.ranks>=1 and np.isfinite(a.pcm),'Invalid run controls')
    gas=history()
    d.mkdir(parents=True,exist_ok=False)
    N=a.hold_ms+a.after_ms
    guard=N if a.pcm==0 else a.hold_ms
    c=dict(steps=N,onset_ms=a.hold_ms,after_ms=a.after_ms,guard_ms=guard,pcm=a.pcm,feedback=False,ranks=a.ranks,
           historical_s=100,restart_record=35918,kinetics=params(a.stage),initial_fluid=gas,solid_dt=.001,point_dt=.0001)
    # Native RELAP reset writes a new restart stream. Never use a link to the source!
    for name in ['tpfhe','tpfh2o','Performance Curve','rstplt']:shutil.copyfile(S/name,d/name)
    c['source_rstplt_sha256']=digest(d/'rstplt')
    require(c['source_rstplt_sha256']=='a18f761c3c3ddcc11eb0914e7e9565361a3ad56a16a58c323f896168d01a9e9c','Wrong historical restart file')
    shutil.copyfile(T/'solid_100s.e',d/'solid_100s.e')
    (d/'restart_guard.dat').write_text(' '.join(map(str,[guard,*gas]))+'\n')
    (d/'indta').write_text('=GTHTR native 100 s restart, local clock reset\n100 restart transnt\n103 35918 cmpress reset\n105 5.0 6.0\n201 3000.0 2.0e-7 1.0e-3 3 10 10 1000\n.\n')
    j=(S/'indtajiaohu').read_bytes()
    require(j.startswith(b'1.0e-2,0,26,'),'Unexpected coupling deck')
    (d/'indtajiaohu').write_bytes(b'1.0e-3'+j[6:])
    point(d,c)
    s=(S/'fuel.i').read_text()
    # Read T and mesh from the same Exodus file. Do not reuse original global IDs.
    s="[Mesh]\n  file = solid_100s.e\n[]\n\n"+s[s.index('[Variables]'):]
    s=change(s,'   order = FIRST','   initial_from_file_var = T\n   initial_from_file_timestep = 1\n   order = FIRST')
    s=change(s,'value = 2.62251524e7','value = 2.62251524e7\n    postprocessor = relative_power')
    s=change(s,'end_time = 300.0',f'end_time = {N/1000:.12g}')
    s=change(s,'  dt = 0.001\n','  dt = 0.001\n  dtmax = 0.001\n  abort_on_solve_fail = true\n')
    s=change(s,'  csv = false',"""  [macro]
    type = CSV
    file_base = solid
    precision = 17
    execute_on = 'INITIAL TIMESTEP_END'
  []""")
    s=change(s,'time_step_interval = 100 ',f'time_step_interval = {a.field_interval or N} ')
    (d/'solid.i').write_text(s+'\n!include coupling.i\n')
    guard_block=f"""
[Postprocessors]
  [transition_time]
    type = TimePostprocessor
    execute_on = 'INITIAL TIMESTEP_END'
  []
[]
[UserObjects]
  [validate_seed]
    type = Terminator
    expression = 'abs(fuel_mean-1098.6800105283348)>1e-6 | abs(graphite_mean-999.0118234712346)>1e-6'
    execute_on = INITIAL
    error_level = ERROR
    message = 'Solid restart field mismatch'
  []
  [validate_hold]
    type = Terminator
    expression = '(transition_time<={guard/1000:.12g}+1e-12) & (abs(fuel_mean-fuel_initial)>0.01 | abs(graphite_mean-graphite_initial)>0.01 | abs(relative_power-1)>1e-8)'
    execute_on = TIMESTEP_END
    error_level = ERROR
    message = 'Pre-insertion drift exceeds tolerance. Perturbation withheld.'
  []
[]
"""
    (d/'coupling.i').write_text((I/'coupling.i').read_text()+guard_block)
    c['input_sha256']={p.name:digest(p) for p in d.iterdir() if p.is_file() and p.name!='rstplt'}
    c['app_sha256']=digest(APP)
    (d/'case.json').write_text(json.dumps(c,indent=2))
    return d
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('destination',type=Path)
    ap.add_argument('--hold-ms',type=int,default=5)
    ap.add_argument('--after-ms',type=int,default=5)
    ap.add_argument('--pcm',type=float,default=0.)
    ap.add_argument('--stage',choices=['BOC','MOC','EOC'],default='BOC')
    ap.add_argument('--ranks',type=int,default=4)
    ap.add_argument('--field-interval',type=int)
    ap.add_argument('--prepare',action='store_true')
    ap.add_argument('--check-only',action='store_true')
    a=ap.parse_args()
    if a.field_interval is not None: require(1<=a.field_interval<=a.hold_ms+a.after_ms,'Invalid field interval')
    d=prepare(a)
    if a.prepare:return
    cmd=(['mpiexec','-n',str(a.ranks)] if a.ranks>1 else [])+[str(APP),'-i','solid.i','--color','off']
    if a.check_only:cmd+=['--check-input']
    print('Working directory',d,flush=True)
    with (d/'run.log').open('w') as log:
        ret=subprocess.run(cmd,cwd=d,stdout=log,stderr=subprocess.STDOUT,env={**os.environ,'OMP_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1'}).returncode
    (d/'exit_code.txt').write_text(str(ret)+'\n')
    if ret or a.check_only or not (d/'solid.csv').exists():
        print((d/'run.log').read_text(errors='replace')[-1400:])
        sys.exit(ret or (0 if a.check_only else 1))
    for script in ['verify.py','check_volume.py']:
        subprocess.run([sys.executable,str(U/'scripts'/script),str(d)],check=True)
if __name__=='__main__':main()
