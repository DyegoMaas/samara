"""Sample rigid clearances in mm. Interfaces in contact are omitted by name on each joint."""
from math import radians, sin, cos, asin, degrees
from itertools import product
import argparse
import json
import numpy as np
from trimesh.collision import CollisionManager
from trimesh.transformations import rotation_matrix
from meshes import read
from hub import PIVOT, YAW_Y, GROUND
from kit import CONE, RECORDS, X, Y, Z, ORIGIN, csv_file


def turn(angle,axis=Z,pivot=ORIGIN):
    return rotation_matrix(radians(angle),axis,pivot)


# The pitch hinge and its linkage are drawn level, then coned about Y.
LEVEL = turn(CONE,Y)
HINGE = (cos(radians(CONE)),0,sin(radians(CONE)))


def coned_motion(motion):
    """Express poses drawn in the level hinge frame in the assembled one."""
    raised=np.linalg.inv(LEVEL)
    return ((posture,raised@t@LEVEL) for posture,t in motion)


class Group:
    def __init__(self,items):
        self.items=items
        self.manager=CollisionManager()
        for k,v in items.items():
            self.manager.add_object(k,v)

    def move(self,t):
        for key in self.items:
            self.manager.set_transform(key,t)
        return self


def closest(moving, fixed, motion, label):
    near=(float('inf'),('', ''),'-')
    first=None
    n=0
    for posture,tr in motion:
        n+=1
        moving.move(tr)
        hit,pairs=moving.manager.in_collision_other(fixed.manager,return_names=True)
        if hit and first is None:
            first=posture,pairs
        if hit:
            near=0,sorted(first[1])[0],first[0]
            continue
        if first is None:
            gap,items=moving.manager.min_distance_other(fixed.manager,return_names=True)
            if gap<near[0]:near=gap,items,posture
    print(label,n,round(near[0],3),near[1],near[2],first or '',flush=True)
    return dict(test=label,positions=n,gap_mm=round(near[0],4),a=near[1][0],b=near[1][1],
                position_deg=near[2],contact=bool(first))


def run(tag):
    parts,meshes=read(tag)
    def filter_parts(nodes='',remove='',keep=''):
        return Group({k:meshes[k] for k,p in parts.items()
                      if (p['frame'] in nodes.split() and p['code'] not in remove.split()) or p['code'] in keep.split()})
    pivot=(0,0,PIVOT)
    sizes=json.loads((RECORDS/f"dimensions{'-mt' if tag=='mt' else ''}.json").read_text())['values']
    shaft_axis=(sizes['motorX']*1000,0,sizes['motorZ']*1000)
    def track(steps,axis,centre=ORIGIN):
        return ((a,turn(a,axis,centre))for a in steps)
    def roll(a):
        return turn(a,Y,pivot)
    def camera():
        for bank,angle in product(range(-18,19,3),range(-82,83,2)):
            yield f'{bank}/{angle}',roll(bank)@turn(angle,X,pivot)
    full=range(0,360,2)
    result=[]
    def check(*args):
        result.append(closest(*args))
    check(filter_parts(keep='H1'),filter_parts('rotor legs yaw roll camera'),track(full,Y,shaft_axis),'H1')
    check(filter_parts('wing','A07 A08 A01 A09 A12 W10'),filter_parts('rotor legs yaw roll camera'),track(range(-9,10),HINGE),'wing')
    check(filter_parts(keep='W10'),filter_parts('rotor','C04 B02'),track(range(-9,10),HINGE),'horn')
    check(filter_parts(keep='A08 A07 A09 A01'),filter_parts(keep='C1 C2'),track(range(-9,10),HINGE),'spar')
    def link():
        for pitch in range(-9,10):
            lever=degrees(asin(1.25*sin(radians(pitch))))
            t=turn(lever,X,(70.5,-38,3))
            yield lever,t
    check(filter_parts(keep='C03'),filter_parts('rotor','C03 C04 S1'),coned_motion(link()),'crank')
    def rod():
        for pitch in range(-9,10):
            t=np.eye(4)
            t[1,3]=-15*sin(radians(pitch))
            t[2,3]=15*(cos(radians(pitch))-1)
            yield pitch,t
    check(filter_parts(keep='C04'),filter_parts('rotor','C03 C04'),coned_motion(rod()),'rod')
    check(filter_parts('legs'),filter_parts('rotor wing'),track(full,Z),'legs-top')
    check(filter_parts('legs','B01'),filter_parts('yaw roll camera','J01 J02 J03 J1 J3 E01 J04'),track(full,Z),'legs-lower')
    check(filter_parts('yaw','J01 J02 J03 J1 J3 J04 E01'),filter_parts('rotor wing prop'),track(full,Z),'lower-top')
    check(filter_parts('roll','G05'),filter_parts('yaw'),track(range(-18,19),Y,pivot),'roll')
    check(filter_parts('camera'),filter_parts('yaw'),camera(),'camera-yaw')
    check(filter_parts('camera','G07 G08'),filter_parts('roll'),track(range(-82,83),X,pivot),'pitch')
    check(filter_parts(keep='G07'),filter_parts('roll','S3'),track(range(-82,83),X,pivot),'pitch-horn')
    check(filter_parts(keep='M1R'),filter_parts(keep='P1 RPM D01 D03 D04'),track(range(0,90,3),Y,shaft_axis),'bell')
    def shaft():
        return track(range(360),Z,(0,YAW_Y,0))
    check(filter_parts(keep='J2 J07'),filter_parts('rotor','J2 M2 J07'),shaft(),'pinion')
    check(filter_parts(keep='J2 J07'),filter_parts(keep='J06'),shaft(),'motor-screws')
    pinion=filter_parts(keep='J2')
    def mesh():
        for a in np.arange(0,10,.1):
            pinion.move(turn(-a,Z,(0,YAW_Y,0)))
            yield round(a,2),turn(a)
    check(filter_parts(keep='J1'),pinion,mesh(),'gears')
    ground=GROUND
    for k,p in parts.items():
        if p['frame'] not in ('roll','camera'):continue
        for _,t in (camera() if p['frame']=='camera' else track(range(-18,19),Y,pivot)):
            ground=min(ground,GROUND+np.min(meshes[k].vertices@t[2,:3])+t[2,3])
    result.append(dict(test='ground-flat',positions=13*83,gap_mm=round(float(ground),4),a='gimbal',b='floor',
                       position_deg='',contact=bool(ground<0)))
    csv_file(RECORDS/f'clearance-{tag}.csv',result)
    print('Floor, without leg deflection',ground,flush=True)
    if any(r['contact']for r in result):raise ValueError('Interference found')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--mt',action='store_true')
    run('mt' if parser.parse_args().mt else 'rs')
