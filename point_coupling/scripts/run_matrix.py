"""Run the four 6-ms comparisons sequentially, always in fresh case folders."""
from pathlib import Path
import subprocess,sys,argparse
p=argparse.ArgumentParser()
p.add_argument('directory',type=Path)
p.add_argument('--ranks',type=int,default=4)
a=p.parse_args()
out=a.directory.resolve()
out.mkdir(exist_ok=False,parents=True)
here=Path(__file__).resolve().parent
for name,pcm,feedback in [('feedback',150,1),('no_feedback',150,0),('zero',0,1),('flat',0,0)]:
    with (out/(name+'.log')).open('w') as log:
        print(name,flush=True)
        subprocess.run([sys.executable,str(here/'run.py'),str(out/name),'--ranks',str(a.ranks),
                        '--steps','6','--pcm',str(pcm),'--feedback',str(feedback),
                        '--field-interval','3' if name=='feedback' else '6'],
                       stdout=log,stderr=subprocess.STDOUT,check=True)
subprocess.run([sys.executable,str(here/'summary.py'),str(out)],check=True)
