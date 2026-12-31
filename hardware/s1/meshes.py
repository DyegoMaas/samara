"""Export the two named STEP assemblies and cache triangles for clearance checks and the local viewer."""

import argparse
import json
from collections import Counter

import cadquery as cq
import numpy as np
import trimesh

from assembly import assembly
from kit import OUT

# Blades, bolts and bushes would swamp the browser mesh at the fit tolerance.
COARSE = set('H1 A12 C02 C05 C06 D03 D04 D05 D06 J06 L06 T09 T11 T12'.split())


def triangulate(shape,tolerance=.006,angle=.15):
    points, triangles=shape.tessellate(tolerance,angle)
    mesh=trimesh.Trimesh([p.toTuple() for p in points], triangles, process=True)
    mesh.update_faces(mesh.nondegenerate_faces())
    mesh.remove_unreferenced_vertices()
    return mesh


def save(kit, step=False):
    economy=kit.economy
    tag='mt' if economy else 'rs'
    folder=OUT/'cad'
    folder.mkdir(exist_ok=True,parents=True)
    compound=cq.Assembly(name='Samara_S1_'+tag.upper())
    count=Counter()
    index={}
    arrays={}
    for part in kit.parts:
        count[part.code]+=1
        key=f'{part.code}_{count[part.code]:02d}'
        rgb=[c/255 for c in bytes.fromhex(part.color)]
        compound.add(part.body,name=key,color=cq.Color(*rgb))
        model=triangulate(part.body,.03,.35) if part.code in COARSE else triangulate(part.body)
        index[key]=dict(code=part.code,name=part.label,color=part.color,group=part.group,frame=part.node,
                       mass=round(part.grams,4),basis=part.basis,printed=part.flat is not None,
                       centre=part.center.round(4).tolist(),bounds=model.bounds.round(3).tolist())
        arrays[key+'v']=model.vertices.astype('f4')
        arrays[key+'f']=model.faces.astype('i4')
    np.savez_compressed(OUT/f'{tag}.npz',index=json.dumps(index,ensure_ascii=False),**arrays)
    print(tag,len(index),'parts,',sum(len(item)for k,item in arrays.items()if k.endswith('f')),'facets')
    if step:
        filename=folder/f'samara-s1-{tag}.step'
        compound.export(str(filename))
        shape=cq.importers.importStep(str(filename)).val()
        assert len(shape.Solids())==sum(len(p.body.Solids()) for p in kit.parts)
        print(filename.name,filename.stat().st_size,'bytes,',len(shape.Solids()),'solids read back')


def read(tag='rs'):
    with np.load(OUT/f'{tag}.npz',allow_pickle=False)as f:
        meta=json.loads(str(f['index']))
        meshes={k:trimesh.Trimesh(f[k+'v'],f[k+'f'],process=False) for k in meta}
    return meta,meshes


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--step',action='store_true')
    parser.add_argument('--mt',action='store_true')
    args=parser.parse_args()
    save(assembly(economy=args.mt),args.step)
