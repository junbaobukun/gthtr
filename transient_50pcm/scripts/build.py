"""Build the isolated coupled executable using the installed MOOSE, bird and RELAP trees."""
from pathlib import Path
import os, shutil, subprocess, json, hashlib
P=Path(__file__).resolve().parents[1]
G=P.parent
B=G.parent/'bird'
L=G.parent/'lib'
M=Path(os.environ.get('MOOSE_DIR',G.parent/'moose')).resolve()
D=P/'build'
A=D/'gthtr'
D.mkdir(exist_ok=True)
A.mkdir(exist_ok=True)
def run(argv,wd=D):
    print(' '.join(map(str,argv)),flush=True)
    subprocess.run(list(map(str,argv)),cwd=wd,check=True,env={**os.environ,'MOOSE_DIR':str(M),'METHOD':'opt'})
def replace(s,x,y):
    if s.count(x)!=1: raise RuntimeError('unexpected source, inspect '+repr(x))
    return s.replace(x,y)
def write(path,s,enc='utf8'):
    path.parent.mkdir(parents=True,exist_ok=True)
    if not path.exists() or path.read_bytes()!=s.encode(enc):path.write_bytes(s.encode(enc))
def copy(src,dest):
    dest.parent.mkdir(parents=True,exist_ok=True)
    if not dest.exists() or src.read_bytes()!=dest.read_bytes():shutil.copyfile(src,dest)
# Keep proprietary source and object files local. Only these two Fortran routines
# and the bridge change. The existing ../lib/libr5cp.so is never overwritten.
s=(L/'r5cp/tran.for').read_text(encoding='latin1')
# Accept either historical sync interval in the upstream file. Only the local
# copy is converted. The replacement block below schedules the 1 ms exchanges.
if '         data next_couple_time /1.0d-2/' in s:
    s=replace(s,'         data next_couple_time /1.0d-2/','         data next_couple_time /1.0d-3/')
    s=replace(s,'       zedr(13)= mod (timehy,1.0d-2)','       zedr(13)= mod (timehy,1.0d-3)')
s=replace(s,'         data next_couple_time /1.0d-3/', '''         integer, save :: sync_index=1
         real*8 accepted_clock,last_clock,delta_clock
         data next_couple_time /1.0d-3/''')
s=replace(s,'       if (zedi(5).eq.0) then','''       last_clock=zedr(14)
       zedr(15)=0.d0
       zedr(16)=0.d0
       zedr(17)=0.d0
       if (zedi(5).eq.0) then''')
# dtstep advances timehy to the NEXT attempted end. Expose only the accepted state.
# The main 201 card caps adaptive dyadic steps on a 1 ms grid. Reject overshoots.
start=s.index('       zedr(13)= mod (timehy,1.0d-3)')
end=s.index('   17    if (.not.btest',start)
s=s[:start]+'''       accepted_clock=timehy-dt
       delta_clock=accepted_clock-last_clock
       if (delta_clock.gt.1.d-13) then
         zedr(15)=zedr(15)+1.d0
         if (zedr(16).eq.0.d0) zedr(16)=delta_clock
         zedr(16)=min(zedr(16),delta_clock)
         zedr(17)=max(zedr(17),delta_clock)
         last_clock=accepted_clock
       endif
       zedr(14)=accepted_clock
       if (jiaohubiaoshifu.eq.1) then
         jiaohubiaoshifu=0
         sync_index=1
         next_couple_time=zedr(3)
         go to 500
       endif
       if (accepted_clock.gt.next_couple_time+5.d-8) then
         error stop 'Missed RELAP sync time'
       endif
       if (abs(accepted_clock-next_couple_time).lt.5.d-8) then
         sync_index=sync_index+1
         next_couple_time=dble(sync_index)*zedr(3)
         go to 500
       endif
'''+s[end:]
s=replace(s,'         integer, save :: sync_index=1',"""         integer, save :: sync_index=1
         logical gt_layers(40,26)
         integer gt_k,gt_b,gt_ptr,gt_u,gt_v""")
anchor='  301  continue'
s=replace(s,anchor,anchor+'\n'+(P/'src/restore_mapping.inc').read_text())
s=replace(s,'       call dtstep\n',(P/'src/monitor.inc').read_text()+'\n       call dtstep\n')
write(D/'tran.for',s,'latin1')
s=(L/'r5cp/htcond.for').read_text(encoding='latin1')
s=replace(s,'if (zedr(1).gt.zedr(2)) then','if (zedi(5).eq.1) then')
write(D/'htcond.for',s,'latin1')
s=replace((L/'relap5d.for').read_text(encoding='latin1'),'name="relap5"','name="point_relap"')
write(D/'point_driver.for',s,'latin1')
write(D/'abort_bridge.c','#include <stdlib.h>\nvoid abort_(void) { abort(); }\n')
run(['gcc','-fPIC','-c','abort_bridge.c'])
run(['gfortran','-std=legacy','-ffixed-line-length-none','-fdollar-ok','-fallow-argument-mismatch','-w','-fPIC','-I',L,'-I',L/'r5cp','-c','tran.for','htcond.for'])
run(['gfortran','-fPIC','-shared','-g','-Wl,-z,defs','-I',L,'point_driver.for','tran.o','htcond.o','abort_bridge.o',L/'libsrc.a','-o','libgt_sync.so'])
for sub in ['src','include','test/src','test/include']:
    for p in (G/sub).rglob('*'):
        if p.suffix not in ['.C','.h'] or p.name=='main.C': continue
        dest=A/p.relative_to(G)
        if p.name=='JunUserObjectVectorPostprocessor.C':
            v=replace(p.read_text(),'  zei[4] = 1;', '''  for (unsigned int group=0; group<26; ++group)
    if (zei[10+6*group+4]!=40)
      mooseError("Expected 40 axial cells for each RELAP channel");
  if (std::abs(_dt-0.001)>1e-12 || std::abs(_t-(_global_array[13]+0.001))>5e-8)
    mooseError("Unexpected solid time or repeated RELAP advance: ", _t);
  zei[4] = 1;''')
            write(dest,v)
        elif p.name in ('fuel.C','shimo.C') and p.parent.name=='materials':
            copy(P/'src/materials'/p.name,dest)
        else: copy(p,dest)
copy(P/'src/JointSteadyTrigger.h',A/'include/JointSteadyTrigger.h')
copy(P/'src/main.C',A/'src/main.C')
for name in ['gthtr.yaml','testroot']:copy(G/name,A/name)
assert (B/'lib/libbird-opt.so').exists(), 'Build bird in opt mode first'
s=replace((G/'Makefile').read_text(),'-L/home/zyj/projects/lib -Wl,-rpath,/home/zyj/projects/lib -lr5cp',
    f'-L{D} -Wl,-rpath,{D} -lgt_sync -L{B}/lib -Wl,-rpath,{B}/lib -lbird-opt')
write(A/'Makefile',s)
run(['make','-j3','-o',M/'framework/libmoose-opt.la','-o',M/'modules/module_loader/lib/libmodule_loader_with_ray_ht-opt.la','-o',M/'modules/heat_transfer/lib/libheat_transfer-opt.la','-o',M/'modules/ray_tracing/lib/libray_tracing-opt.la'],A)
deps=subprocess.check_output(['ldd',str(A/'gthtr-opt')],text=True)
assert 'not found' not in deps and 'libgt_sync.so' in deps and 'libbird-opt' in deps
write(D/'ldd.log',deps)
files=[P/'src/materials/fuel.C',P/'src/materials/shimo.C',P/'src/main.C',P/'src/JointSteadyTrigger.h',G/'problems/fuel.i',B/'point.i',B/'lib/libbird-opt.so',L/'libsrc.a',L/'r5cp/tran.for',L/'r5cp/htcond.for',D/'libgt_sync.so',A/'gthtr-opt',A/'lib/libgthtr-opt.so']
write(D/'manifest.json',json.dumps({str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in files},indent=2))
print('BUILD OK')
