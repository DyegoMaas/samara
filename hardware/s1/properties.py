"""Link assembled masses and organ locations to the flight solver. SI in the exported API."""

import json
import numpy as np
from assembly import assembly
from kit import CONE, LAB, ORIGIN, RECORDS, cg, mass, inertia, csv_file
from hub import PIVOT,GROUND
from wing import ROOT,TIP,CHORD,DELTA,PITCH,TWIST,PIVOT as HINGE
from propulsion import PROP_Y, HEIGHT_MT, HEIGHT_RS
from balance import MOTOR_END, TRAY, PACK, AVIONICS, AFT, PACK_Z
from hub import AFT_X

R = ('rotor','wing','prop')
L = ('yaw','roll','camera')


def props(kit):
    items=kit.parts
    rotating,lower,gear = (kit.select(*group) for group in [R,L,('legs',)])
    def component(*codes):
        return mass([p for p in items if p.code in codes])*.001

    origin=[0,0,cg(items)[2]]
    ir=inertia(rotating,origin)*1e-9
    il=inertia(lower,origin)*1e-9
    ig=inertia(gear,origin)*1e-9
    transverse=.5*(il[0,0]+il[1,1]+ig[0,0]+ig[1,1])
    pivot=[0,0,PIVOT]
    # The pitch hinge follows the coned spar, so the wing tensor is given in that frame.
    c,s=np.cos(np.radians(CONE)),np.sin(np.radians(CONE))
    frame=np.array([[c,0,-s],[0,1,0],[s,0,c]])
    blade=frame.T@inertia(kit.select('wing'),ORIGIN)@frame*1e-9
    motor_x,motor_z=(kit.adjustment[k] for k in ('motor_x','motor_z'))
    shaft=inertia([p for p in items if p.code in ('M1R','D02','H1')],[motor_x,PROP_Y,motor_z])[1,1]
    out=dict(rotor=mass(rotating)*.001, lower=mass(lower)*.001, gear=mass(gear)*.001,
             mass=mass(items)*.001,upper=-origin[2]*.001,loadHeight=-cg(lower)[2]*.001,
             cameraDrop=-PIVOT*.001, gearDrop=GROUND*.001,station=.110,
             rotorCG=cg(rotating)[2]*.001, legCG=cg(gear)[2]*.001,
             ixx=ir[0,0]+transverse,iyy=ir[1,1]+transverse,izz=ir[2,2],
             ixy=ir[0,1],ixz=ir[0,2],iyz=ir[1,2],
             yawI=il[2,2],rollI=inertia(kit.select("roll","camera"),pivot)[1,1]*1e-9,
             cameraI=inertia(kit.select("camera"),pivot)[0,0]*1e-9,
             hingeI=blade[0,0],wingXY=blade[0,1],wingXZ=blade[0,2],wingYZ=blade[1,2],wingYY=blade[1,1],wingZZ=blade[2,2],
             propI=shaft*1e-9,
             wing=mass(kit.select("wing"))*.001, battery=component("BT1"),
             motor=component('M1','M1R','H1','D02'),motorX=motor_x*.001,motorZ=motor_z*.001,cone=np.radians(CONE),propY=(PROP_Y-(HEIGHT_MT-HEIGHT_RS if kit.economy else 0))*.001,
             root=ROOT*.001,radius=TIP*.001,chord=CHORD*.001,flare=DELTA/CHORD,
             pitch=PITCH,twist=TWIST,pivot=HINGE,
             trayX=kit.adjustment['beam_x']*.001,trayY=kit.adjustment['battery_y']*.001,
             packZ=PACK_Z*.001,aftX=AFT_X*.001,aftY=AFT*.001,packStation=kit.adjustment['pack_station']*.001)
    assert abs(sum(out[k] for k in ['rotor','lower','gear'])-out['mass'])<1e-10
    assert np.linalg.norm(cg(rotating)[:2])<.01, cg(rotating)
    assert np.linalg.norm(cg(lower)[:2])<1.0,cg(lower)
    return out


def records(kit,suffix):
    rows=[]
    for p in kit.parts:
        x,y,z=p.center
        rows.append(dict(code=p.code,part=p.label,group=p.group,frame=p.node,grams=round(p.grams,4),
                         x_mm=round(x,3),y_mm=round(y,3),z_mm=round(z,3),basis=p.basis))
    csv_file(RECORDS/f'mass{suffix}.csv',rows)
    summary=[dict(group=group,grams=round(mass([p for p in kit.parts if p.group==group]),3))
             for group in sorted({p.group for p in kit.parts})]
    return summary


def scales(kit):
    """Aggregate each weighing as a rigid mass with its own centroid and central tensor."""
    items = kit.select(*R)
    groups = [
        [p for p in items if p.code in ('M1', 'M1R')],
        [p for p in items if p.code == 'H1'],
        kit.select('wing'),
        [p for p in items if p.code == 'BT1'],
        [p for p in items if p.code == 'ESC'],
        [p for p in items if p.code == 'S1'],
        [p for p in items if p.code in MOTOR_END and p.code not in ('M1', 'M1R', 'H1')],
        [p for p in items if p.group == PACK and p.code != 'BT1']
    ]
    assert len({id(p) for row in groups for p in row}) == sum(map(len, groups))
    axis = [kit.adjustment['motor_x'], 0, kit.adjustment['motor_z']]
    shaft, prop = (inertia([p for p in items if p.code == code], axis)[1, 1]*1e-9 for code in ('M1R', 'H1'))
    for i, row in enumerate(groups):
        center = cg(row)
        tensor = inertia(row, center)*1e-9
        yield (mass(row)*.001, *list(center*.001), *tensor.diagonal(), tensor[0,1], tensor[0,2],
               tensor[1,2], {0: shaft, 1: prop}.get(i, 0))


def export(kit):
    suffix='-mt' if kit.economy else ''
    values={k:float(f"{v:.11g}")for k,v in props(kit).items()}
    summary=records(kit,suffix)
    data=dict(values=values,groups=summary)
    (RECORDS/f'dimensions{suffix}.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    print(values)
    return values, list(scales(kit))


def header(rs_kit,mt_kit):
    rs, mt = rs_kit[0], mt_kit[0]
    with (LAB/'dimensions.h').open('w')as f:
        print('#pragma once\n#include "maths.h"\n// Generated by hardware/s1/properties.py. SI units and degrees.\nnamespace S1 {',file=f)
        print('struct Dimensions {',file=f)
        for name in rs:
            print(f' double {name};',file=f)
        print('};',file=f)
        for kind,values in [('rs',rs),('mt',mt)]:
            print(f'constexpr Dimensions {kind}={{',file=f)
            for name in rs:
                print(f' {values[name]:.11g}, // {name}',file=f)
            print('};',file=f)
        print('inline const Dimensions& data(double hardware){return hardware>1.5?mt:rs;}',file=f)
        print('struct Weighing { double mass; Vec center,diagonal,products; double shaft; };',file=f)
        for kind,table in [('rs',rs_kit[1]),('mt',mt_kit[1])]:
            print(f'constexpr Weighing {kind}Scale[]={{',file=f)
            for row in table:
                v = [f'{x:.13g}' for x in row]
                vectors = ['{'+','.join(v[i:i+3])+'}' for i in (1,4,7)]
                print(' {'+','.join([v[0],*vectors,v[10]])+'},',file=f)
            print('};',file=f)
        print('inline const Weighing* scale(double hardware){return hardware>1.5?mtScale:rsScale;}\n}',file=f)


if __name__=='__main__':
    header(export(assembly()),export(assembly(economy=True)))
