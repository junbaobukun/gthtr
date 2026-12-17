"""Independent integration of HEX8 T over the saved 3-D Exodus states."""
from pathlib import Path
import json,sys,csv
import numpy as np
from scipy.io import netcdf_file
d=Path(sys.argv[1])
signs=np.array([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],
                [-1,-1, 1],[1,-1, 1],[1,1, 1],[-1,1, 1]],dtype=float)
with netcdf_file(str(d/'transient_output.e'),mmap=True) as nc:
    v=nc.variables
    ids=v['eb_prop1'][:].copy()
    np.testing.assert_array_equal(ids,[1,2])
    xyz=np.column_stack([v['coord'+ax][:] for ax in 'xyz'])
    t=v['time_whole'][:].copy()
    if not len(t): raise RuntimeError('No saved temperature fields')
    wanted={int(round(x/.001)) for x in t}
    with (d/'solid.csv').open() as fp:
        s={i:row for i,row in enumerate(csv.DictReader(fp)) if i in wanted}
    if s.keys()!=wanted: raise RuntimeError('CSV and field times disagree')
    assert v['name_nod_var'][0].tobytes().split(b'\0')[0].strip()==b'T'
    result={}
    for block in (1,2):
        conn=v['connect'+str(block)][:].astype(int)-1
        if conn.shape[1]!=8: raise ValueError('Expected HEX8')
        nodal_weights=np.zeros(len(xyz))
        for begin in range(0,len(conn),20000):
            c=conn[begin:begin+20000]
            x=xyz[c]
            w=np.zeros(c.shape)
            for q in signs/np.sqrt(3.):
                factors=1+signs*q
                N=np.prod(factors,axis=1)/8
                dN=np.column_stack([signs[:,i]*np.prod(np.delete(factors,i,axis=1),axis=1)/8 for i in range(3)])
                J=np.swapaxes(x,1,2)@dN
                det=np.linalg.det(J)
                if not np.all(det>0):raise ValueError('Nonpositive Jacobian')
                w+=det[:,None]*N
            np.add.at(nodal_weights,c,w)
        volume=nodal_weights.sum()
        result[block]=(volume,np.array([v['vals_nod_var1'][i]@nodal_weights for i in range(len(t))]))
    V1,F=result[1]
    V2,G=result[2]
    rows=[]
    for i,time in enumerate(t):
        j=int(round(time/.001))
        np.testing.assert_allclose(float(s[j]['time']),time,atol=1e-12,rtol=0)
        ref=[F[i]/V1,G[i]/V2,(F[i]+G[i])/(V1+V2)]
        got=[float(s[j][k]) for k in ['fuel_mean','graphite_mean','solid_mean']]
        diff=np.max(np.abs(np.subtract(ref,got)))
        np.testing.assert_allclose(got,ref,atol=1e-7,rtol=0)
        rows.append(dict(time_s=time,fuel_K=ref[0],graphite_K=ref[1],solid_K=ref[2],max_diff_K=diff))
    summary=dict(status='PASS',fuel_volume_m3=V1,graphite_volume_m3=V2,checks=rows)
    del v
(d/'volume_check.json').write_text(json.dumps(summary,indent=2))
print(json.dumps(summary,indent=2))
