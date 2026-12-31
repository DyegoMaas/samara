"""Bed layouts and bench tools. Standard 3MF in millimetres without printer settings."""

from collections import Counter
import csv
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from xml.etree import ElementTree as ET

import numpy as np
import trimesh

from kit import OUT, X, box, yrod, zrod, on_bed, cut, csv_file
from propulsion import PLATE, mounting_holes
from jigs import set_up

FOLDER = OUT/'mesas'
NAMESPACE = 'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'
CONTENT = """<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
 <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
 <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>
</Types>"""
RELS = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
 <Relationship Target="/3D/3dmodel.model" Id="main" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>
</Relationships>"""


def gauges():
    plate = mounting_holes(yrod(0,PLATE,33,0),0,0)
    gauge = box(100,28,4,50,14,2)
    for x, d in [(12,15.15),(31,12.15),(48,10.15),(63,8.15)]:
        gauge = cut(gauge,zrod(-1,5,d,x,14))
    gauge = cut(gauge,box(10.4,10.4,6,80,14,2))
    for y,d in [(6,1.7),(14,2.12),(22,2.2)]:
        gauge = cut(gauge,zrod(-1,5,d,94,y))
    gauge = cut(gauge,box(4,4,6,0,0,2))
    return {'Q1':on_bed(plate,(90,0,0)), 'Q2':gauge}


def layout():
    yield '00_encaixes', [('Q1',37,93),('Q2',82,96)]
    yield '01_nucleo_modulo_suportes', [
        ('C1',12,12),('G2',128,12),('G3',128,64),('P1',168,12),('T4',14,112),('T3',62,112)]
    yield '02_trem_mesa_suportes', [('L1',12,12),('G1',134,12)]
    stations=[8,28.3,49.3,71,93.4,116.4,140.1,164.5,189.6]
    yield '03_nervuras', [(f'W{i+1}',54-2.25*i,y) for i,y in enumerate(stations)]
    yield '04_transmissao', [
        ('J1',40,40),('J2',84,40),('J3',128,40),('C2',40,84),('G4',99,84),('W10',99,103),
        *[('L3',132+15*i,84) for i in range(4)],('L5',132,101)]
    yield '05_bercos', [('Q3',47,38),('Q4',41,93),('Q5',35,148)]


def mf(path, jobs):
    doc=ET.Element('model',{'unit':'millimeter', 'xml:lang':'pt-BR', 'xmlns':NAMESPACE})
    resources=ET.SubElement(doc,'resources')
    build=ET.SubElement(doc,'build')
    ids={}
    bounds=[]
    stats=[]
    for name,x,y in jobs:
        file=(FOLDER if name.startswith('Q') else OUT/'impressao')/(name+'.stl')
        mesh=trimesh.load_mesh(file)
        mesh.update_faces(mesh.nondegenerate_faces())
        mesh.remove_unreferenced_vertices()
        assert mesh.is_volume and mesh.body_count==1, name
        mesh.apply_translation([x,y,0]-mesh.bounds[0])
        lo,hi=mesh.bounds
        assert min(lo[:2])>=7.99 and max(hi[:2])<=212.01, (name,lo,hi)
        for a,b,key in bounds:
            assert np.maximum(a[:2]-hi[:2],lo[:2]-b[:2]).max()>=3, (name,key)
        bounds.append((lo,hi,name))
        stats.append(dict(plate=path.stem,part=name,x_mm=x,y_mm=y,area_x=round(hi[0]-x,2),
                          area_y=round(hi[1]-y,2),height_mm=round(hi[2],2)))
        if name not in ids:
            code=ids[name]=str(len(ids)+1)
            obj=ET.SubElement(resources,'object',id=code,name=name,type='model')
            geom=ET.SubElement(obj,'mesh')
            vertices=ET.SubElement(geom,'vertices')
            for v in mesh.vertices-lo:
                ET.SubElement(vertices,'vertex',dict(zip('xyz',[f'{c:.6f}' for c in v])))
            faces=ET.SubElement(geom,'triangles')
            for a,b,c in mesh.faces:
                ET.SubElement(faces,'triangle',v1=str(a),v2=str(b),v3=str(c))
        ET.SubElement(build,'item',objectid=ids[name],transform=f'1 0 0 0 1 0 0 0 1 {x} {y} 0')
    with ZipFile(path,'w',ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', CONTENT)
        z.writestr('_rels/.rels', RELS)
        z.writestr('3D/3dmodel.model',ET.tostring(doc,encoding='utf-8',xml_declaration=True))
    return stats


def build():
    FOLDER.mkdir(exist_ok=True,parents=True)
    for name,item in (gauges()|set_up()).items():
        item.exportStl(str(FOLDER/f'{name}.stl'),tolerance=.01,angularTolerance=.12,relative=False,parallel=False)
    rows=[]
    for name,jobs in layout():
        rows+=mf(FOLDER/(name+'.3mf'),jobs)
    counts=Counter(r['part'] for r in rows if not r['part'].startswith('Q'))
    with (OUT/'impressao'/'mesa.csv').open() as f:
        assert counts=={r['code']:int(r['quantity']) for r in csv.DictReader(f)}
    csv_file(FOLDER/'layout.csv',rows)
    print(sum(counts.values()),'assembly parts, two fit gauges and three cradles')


if __name__=='__main__':
    build()
