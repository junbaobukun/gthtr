"""Create one isolated experiment. Requires conda activate moose."""
import os,sys,shutil,subprocess,json,argparse,hashlib,math
from pathlib import Path
P=Path(__file__).resolve().parents[1]
G=P.parent
B=G.parent/'bird'
S=G/'problems'
exe=P/'build/gthtr/gthtr-opt'
cli=argparse.ArgumentParser()
cli.add_argument('destination',type=Path)
cli.add_argument('--steps',type=int,default=6,help='number of 1-ms solid steps')
cli.add_argument('--pcm',type=float,default=150.)
cli.add_argument('--onset-ms',type=int,default=1)
cli.add_argument('--feedback',type=int,choices=(0,1),default=1)
cli.add_argument('--ranks',type=int,default=4)
cli.add_argument('--prepare',action='store_true')
cli.add_argument('--check-only',action='store_true')
cli.add_argument('--field-interval',type=int,default=None)
a=cli.parse_args()
if a.field_interval is None:a.field_interval=a.steps
if min(a.steps,a.ranks,a.field_interval)<1 or a.onset_ms<0 or not math.isfinite(a.pcm):
    cli.error('Invalid step count, onset, rank count or amplitude')
d=a.destination.resolve()
d.mkdir(exist_ok=False,parents=True)
def change(s,x,y):
    if s.count(x)!=1:raise ValueError('Inspect local input before adapting '+repr(x))
    return s.replace(x,y)
def save(n,s): (d/n).write_text(s.rstrip()+'\n')
for n in ['gthtr300.e','Performance Curve','tpfhe','tpfh2o']:
    shutil.copy2(S/n,d/n)
for n in ['coupling.i','feedback.i']:shutil.copyfile(P/'inputs'/n,d/n)
# Keep adaptive advancement, with the exchange period as its upper limit.
s=(S/'indta').read_bytes()
key=b'201   3000.0     2.0e-7    2.0e-2'
(d/'indta').write_bytes(change(s,key,b'201   3000.0     2.0e-7    1.0e-3'))
s=(S/'indtajiaohu').read_bytes()
if not s.startswith(b'1.0e-2,0,26,'):raise RuntimeError('Unexpected coupling layout')
(d/'indtajiaohu').write_bytes(b'1.0e-3'+s[6:])
s=(S/'fuel.i').read_text()
s=change(s,'value = 2.62251524e7','value = 2.62251524e7\n    postprocessor = relative_power')
s=change(s,'end_time = 300.0',f'end_time = {a.steps/1000:.12g}')
s=change(s,'  dt = 0.001\n','  dt = 0.001\n  dtmax = 0.001\n  abort_on_solve_fail = true\n')
s=change(s,'  csv = false',"""  [macro]
    type = CSV
    file_base = solid
    precision = 17
    execute_on = 'INITIAL TIMESTEP_END'
  []""")
s=change(s,'time_step_interval = 100 ',f'time_step_interval = {a.field_interval} ')
save('solid.i',s+'\n\n!include coupling.i\n')
s=(B/'point.i').read_text()
s=s[:s.index('[Functions]')]+s[s.index('[GlobalParams]'):]
# The control supplies one total reactivity. Prevent double-counting in the
# original bird Power kernel, whose other two multipliers are now zero.
s=change(s,'kef_fuel = kef_fuel','kef_fuel = 0')
s=change(s,'kef_shimo = kef_shimo','kef_shimo = 0')
s=change(s,'rho_pod=-0.007','rho_pod = 0')
s=change(s,'initial_condition = 1','initial_condition = $'+'{power0}')
s=change(s,'  end_time = 1\n',f'  end_time = {a.steps/1000:.12g}\n  dtmax = 0.0001\n  abort_on_solve_fail = true\n')
s=s[:s.index('[Outputs]')]+"""[Outputs]
  console = false
  [micro]
    type = CSV
    file_base = micro
    precision = 17
    execute_on = 'INITIAL TIMESTEP_END'
  []
[]
!include feedback.i
"""
save('kinetics.i',f'insert_pcm = {a.pcm:.15g}\nonset_s = {a.onset_ms/1000:.12g}\nfeedback = {a.feedback}\n'+s)
config=vars(a).copy()
config['destination']=str(d)
config['input_sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in d.iterdir() if p.is_file()}
(d/'case.json').write_text(json.dumps(config,indent=2))
if a.prepare:sys.exit(0)
cmd=(['mpiexec','-n',str(a.ranks)] if a.ranks>1 else [])+[str(exe),'-i','solid.i']
if a.check_only:cmd.append('--check-input')
print('Running',cmd,'in',d,flush=True)
env={**os.environ,'OMP_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'1'}
with (d/'run.log').open('w') as fp:
    ret=subprocess.run(cmd,cwd=d,env=env,stdout=fp,stderr=subprocess.STDOUT)
(d/'exit_code.txt').write_text(str(ret.returncode)+'\n')
if ret.returncode or a.check_only:
    print((d/'run.log').read_text(errors='replace')[-1800:])
    sys.exit(ret.returncode)
subprocess.run([sys.executable,str(P/'scripts/verify.py'),str(d)],check=True)
if a.field_interval<=a.steps:
    subprocess.run([sys.executable,str(P/'scripts/check_volume.py'),str(d)],check=True)
