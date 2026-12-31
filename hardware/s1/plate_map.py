"""Project the upward STL faces into labelled plan views in the 3MF coordinate system."""

import csv
import json
import shapely as geo
import trimesh
from kit import OUT, RECORDS


def plan(path):
    mesh=trimesh.load_mesh(path)
    faces=mesh.triangles[mesh.face_normals[:,2]>1e-7,:,:2]-mesh.bounds[0,:2]
    outline=geo.union_all(geo.polygons(faces),grid_size=.001).simplify(.055)
    assert not outline.is_empty and outline.is_valid
    def loop(ring):
        return 'M'+' '.join(f'{x:.2f},{y:.2f}'for x,y in ring.coords)+'Z'
    return ''.join(loop(ring) for area in geo.get_parts(outline)
                   if area.area>.005 for ring in [area.exterior,*area.interiors])


def generate():
    outlines={}
    plates={}
    with (OUT/'mesas/layout.csv').open() as f:
        for row in csv.DictReader(f):
            name=row['part']
            folder='mesas' if name.startswith('Q') else 'impressao'
            if name not in outlines:
                outlines[name]=plan(OUT/folder/(name+'.stl'))
            plates.setdefault(row['plate'],[]).append([name,*[float(row[k])
                for k in ('x_mm','y_mm','area_x','area_y')]])
    (RECORDS/'layouts.json').write_text(json.dumps(dict(plates=plates,outlines=outlines),
                                                     separators=(',',':'))+'\n')
    print(len(outlines),'projections on',len(plates),'beds')


if __name__=='__main__':
    generate()
