"""Pack assembled triangles once. Quantization step 0.01 mm, variants share meshes."""

import json
from pathlib import Path
import numpy as np
from kit import LAB
from meshes import read


def pack():
    base,meshes=read()
    other,variants=read('mt')
    buf=bytearray()
    def geometry(mesh):
        centre=np.round(mesh.bounds.mean(axis=0),2)
        vertices=np.rint((mesh.vertices-centre)*100)
        assert abs(vertices).max()<=32767 and len(vertices)<65536
        start=len(buf)
        buf.extend(vertices.astype('<i2').tobytes())
        buf.extend(mesh.faces.astype('<u2').tobytes())
        return dict(offset=start,origin=centre.tolist(),count=len(vertices),indices=mesh.faces.size)

    for key,item in base.items():
        mesh=meshes[key]
        item['shape']=geometry(mesh)
        alt=other[key]
        delta=(np.array(alt['centre'])-np.array(item['centre'])).round(4)
        changes={k:v for k,v in alt.items() if v!=item[k]}
        shifted=(np.allclose(mesh.bounds+delta,variants[key].bounds,atol=.001)
                 and np.allclose(mesh.area,variants[key].area,rtol=1e-5))
        if not shifted:
            changes['shape']=geometry(variants[key])
        elif np.linalg.norm(delta)>.0001:
            changes['shape']=item['shape']|dict(origin=(item['shape']['origin']+delta).round(4).tolist())
        if changes:item['mt']=changes
    (LAB/'parts.bin').write_bytes(buf)
    (LAB/'parts.json').write_text(json.dumps(base,ensure_ascii=False,separators=(',',':'))+'\n')
    print(len(base),len(buf),'bytes')


if __name__=='__main__':
    pack()
