"""Exercise the compiled feedback function in birdApp, independently of the solid solve."""
from pathlib import Path
import sys,subprocess,csv,json,shutil
import numpy as np
P=Path(__file__).resolve().parents[1]
app=P/'build/gthtr/gthtr-opt'
out=Path(sys.argv[1]).resolve()
out.mkdir(exist_ok=False)
cases=[('heating',740,760),('cooling',760,740),('lower',400,575),('upper',925,1100),
       ('neutral',750,750),('out_of_table',1000,1101)]
result=[]
for label,a,b in cases:
    d=out/label
    subprocess.run([sys.executable,str(P/'scripts/run.py'),str(d),'--prepare','--steps','1','--pcm','0'],check=True)
    cmd=[str(app),'--app','birdApp','-i','kinetics.i','Executioner/num_steps=1',
         'Postprocessors/tf/default='+str(b),'Postprocessors/tg/default='+str(b),
         'Postprocessors/tf0/default='+str(a),'Postprocessors/tg0/default='+str(a)]
    with (d/'log').open('w') as f:
        r=subprocess.run(cmd,cwd=d,stdout=f,stderr=subprocess.STDOUT)
    log=(d/'log').read_text(errors='replace')
    if label=='out_of_table':
        if r.returncode==0 or 'outside tabulated range' not in log:raise ValueError(log[-700:])
        result.append({'case':label,'rejected':True})
        continue
    if r.returncode:raise ValueError(log[-1000:])
    with (d/'micro.csv').open() as f:
        last=list(csv.DictReader(f))[-1]
    # The trapezoidal rule is exact on each 1-K subinterval of this linear table.
    rx=[]
    for key,y in [('rf_pcm',[-3.88,-2.82,-2.06]),('rg_pcm',[-1.30,-1.00,-.48])]:
        grid=np.arange(min(a,b),max(a,b)+1)
        v=np.interp(grid,[400,750,1100],y)
        ref=np.sign(b-a)*sum((v[1:]+v[:-1])/2)
        np.testing.assert_allclose(float(last[key]),ref,rtol=0,atol=1.e-9)
        rx.append(float(last[key]))
    result.append({'case':label,'reference_K':a,'temperature_K':b,'fuel_pcm':rx[0],'graphite_pcm':rx[1]})
(out/'results.json').write_text(json.dumps(result,indent=2))
print(result)
