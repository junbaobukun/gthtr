"""Two deliberate bad-state tests in disposable new directories."""
from pathlib import Path
from types import SimpleNamespace
import sys, subprocess, json
from run import prepare,APP,require
root=Path(sys.argv[1]).resolve()
root.mkdir(parents=True,exist_ok=False)
tests=[]
for label,expected in [('fluid','RELAP restore mismatch'),('solid','Solid restart field mismatch')]:
    d=prepare(SimpleNamespace(destination=root/label,hold_ms=5,after_ms=5,pcm=10.,stage='BOC',field_interval=5,ranks=1))
    if label=='fluid':
        p=d/'restart_guard.dat'
        t=p.read_text().split()
        t[1]=str(float(t[1])+1)
        p.write_text(' '.join(t)+'\n')
    else:
        p=d/'coupling.i'
        p.write_text(p.read_text().replace('fuel_mean-1098.6800105283348','fuel_mean-1097.6800105283348'))
    with (d/'guard.log').open('w') as fp:
        result=subprocess.run([str(APP),'-i','solid.i','--color','off'],cwd=d,stdout=fp,stderr=subprocess.STDOUT,timeout=100)
    log=(d/'guard.log').read_text(errors='replace')
    require(result.returncode!=0 and expected in log,log[-1000:])
    require('Time Step 1,' not in log,'Unexpected step after a bad restore')
    tests.append(dict(mismatch=label,diagnostic=expected,rejected_before_first_step=True))
    print(tests[-1],flush=True)
(root/'guard_tests.json').write_text(json.dumps(tests,indent=2))
