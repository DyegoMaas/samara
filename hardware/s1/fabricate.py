"""Export a single oriented mesh per printable part. Purchased items only appear in CAD."""

from collections import Counter
from pathlib import Path
import hashlib
from kit import OUT, PA12, X, corners, csv_file, rot
from assembly import assembly
from propulsion import MOTOR, SPINNER, propeller
import trimesh as tm


def export_prints(kit):
    directory=OUT/'impressao'
    directory.mkdir(exist_ok=True,parents=True)
    numbered=Counter(p.code for p in kit.parts if p.flat is not None)
    rows=[]
    for code,p in sorted(kit.printed().items()):
        target=directory/(code+'.stl')
        p.flat.exportStl(str(target), tolerance=.025, angularTolerance=.15,relative=False,parallel=False)
        mesh=tm.load_mesh(target)
        mesh.update_faces(mesh.nondegenerate_faces())
        mesh.remove_unreferenced_vertices()
        if not mesh.is_volume or mesh.body_count!=1 or mesh.extents[:2].max()>171:
            raise ValueError(f"{code}: {mesh.is_volume}, {mesh.body_count} {mesh.extents}")
        ratio=mesh.volume/p.body.Volume()
        assert abs(ratio-1)<.008, (code,ratio)
        dim=mesh.extents.round(2)
        digest=hashlib.sha256(target.read_bytes()).hexdigest()
        rows.append(dict(code=code,part=p.label,quantity=numbered[code],support=int(p.support),
                         x_mm=dim[0],y_mm=dim[1],z_mm=dim[2],volume_mm3=round(mesh.volume,2),
                         triangles=len(mesh.faces),sha256=digest))
        print(code,numbered[code],dim,round(mesh.volume*.00127,2))
    csv_file(directory/'mesa.csv',rows)


def export_propeller():
    """Write S1-H1 for a PA12 print service, axis along Z and mounting face at zero. Kept apart from the PETG parts."""
    folder=OUT/'helice-PA12'
    folder.mkdir(exist_ok=True,parents=True)
    body=rot(propeller().translate((-MOTOR,-SPINNER,0)),X,-90)
    assert len(body.Solids())==1 and body.isValid()
    body.exportStep(str(folder/'S1-H1.step'))
    body.exportStl(str(folder/'S1-H1.stl'),tolerance=.01,angularTolerance=.1,relative=False,parallel=False)
    mesh=tm.load_mesh(folder/'S1-H1.stl')
    assert mesh.is_volume and mesh.body_count==1
    print('S1-H1 PA12',mesh.extents.round(2),round(mesh.volume*PA12,2),'g')


if __name__=='__main__':
    export_prints(assembly(False))
    export_propeller()
