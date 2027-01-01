"""Free-spinning landing gear: a PETG spider with four straight carbon struts. Distances in mm."""

import csv
from math import hypot, pi
from kit import (BLACK, CARBON, COPPER, ORIGIN, RECORDS, SLATE, STEEL_BLUE, TEAL, X, Z,
                 bar, box, cut, join, rot, slab, zrod)
from hub import GROUND
from shapely.geometry import Polygon

ANGLE = 45
BEARING = (-30.5,-27)
STRUT, STRUT_BORE = 3, 2
ARM_WIDTH = 4.0
# Radius and height of the strut ends. The knee clears the electronics deck.
KNEE = (50.0,-29.5)
TOE = (110.0,-(GROUND-2.6))
ROOT = 7.0
# Two bosses beside the bearing seat take the cap screws.
SCREW, BOSS = 8.3, 5.4
LENGTH = hypot(TOE[0]-KNEE[0],TOE[1]-KNEE[1])
PETG_E, CARBON_E = 1900., 110000.


def along(distance):
    """Point on the strut centreline, measured from the knee."""
    f=distance/LENGTH
    return KNEE[0]+f*(TOE[0]-KNEE[0]),0,KNEE[1]+f*(TOE[1]-KNEE[1])


def arm_height(r):
    t=(r-ROOT)/(KNEE[0]-ROOT)
    return 9.0-3.0*min(1,max(0,t))


def spider():
    low,high=BEARING
    ring=zrod(low-1.4,high+.6,16)
    top=high+.6
    profile=Polygon([(ROOT-1,top),(KNEE[0]+1.5,top),(KNEE[0]+1.5,top-arm_height(KNEE[0])),(ROOT-1,top-9)])
    socket=bar(along(-2.6),along(12),6)
    for j in range(4):
        blade=rot(slab(profile,ARM_WIDTH),X,90).translate((0,ARM_WIDTH/2,0))
        ring=join(ring,rot(join(blade,socket),Z,ANGLE+90*j))
    ring=join(ring,*[zrod(top-7,top,BOSS,s*SCREW) for s in (-1,1)])
    ring=cut(ring,zrod(low-20,high+2,11),zrod(low,high+2,12.15),
             *[rot(bar(along(0),along(14),STRUT+.12),Z,ANGLE+90*j) for j in range(4)],
             *[zrod(top-6,high+2,1.7,s*SCREW) for s in (-1,1)])
    return cut(ring,zrod(top,top+12,130),zrod(low-14,low-1.4,14.2))


def cap():
    top=BEARING[1]+.6
    body=cut(join(zrod(top,top+1,16),zrod(top-.55,top,12),*[zrod(top,top+1,BOSS,s*SCREW) for s in (-1,1)]),zrod(top-2,top+2,11))
    return cut(body,*[zrod(top-2,top+2,2.1,s*SCREW) for s in (-1,1)])


def foot(j):
    body=join(bar(along(LENGTH-9),along(LENGTH-.4),5.2),zrod(-GROUND,-GROUND+3.2,9,TOE[0]))
    body=cut(body,bar(along(LENGTH-10),along(LENGTH-2.4),STRUT+.1),box(40,40,10,TOE[0],0,-GROUND-5))
    return rot(body,Z,ANGLE+90*j)


def landing(kit):
    add=kit.add
    add('L1','Aranha do trem','legs','Trem',SLATE,spider(),print_as=(180,0,ANGLE),support=True)
    for j in range(4):
        strut=rot(bar(along(.2),along(LENGTH-2.6),STRUT,bore=STRUT_BORE),Z,ANGLE+90*j)
        add('L2',f'Haste de carbono Ø3 × 2 × {LENGTH-2.8:.0f}','legs','Trem',BLACK,strut,density=CARBON)
        add('L3','Sapata','legs','Trem',COPPER,foot(j),print_as=ORIGIN)
    add('L5','Tampa do rolamento','legs','Trem',TEAL,cap(),print_as=ORIGIN)
    for s in (-1,1):
        top=BEARING[1]+1.6
        add('L06','M2 × 5 para plástico','legs','Trem',STEEL_BLUE,
            join(zrod(top-4.8,top,1.65,s*SCREW),zrod(top,top+1.2,3.6,s*SCREW)),.18)
    add('B01','MR128 ZZ · trem','legs','Trem',STEEL_BLUE,zrod(*BEARING,12,bore=8),1.4)


def bending(load):
    """Vertical travel of one foot and peak stresses in N, mm and MPa. Small-deflection beam."""
    inertia=pi*(STRUT**4-STRUT_BORE**4)/64
    lever=TOE[0]-KNEE[0]
    slope=lever/LENGTH
    travel=load*slope**2*LENGTH**3/(3*CARBON_E*inertia)
    n,reach=200,KNEE[0]-ROOT
    peak=0
    for i in range(n):
        r=ROOT+(i+.5)*reach/n
        h=arm_height(r)
        moment=load*(TOE[0]-r)
        travel+=moment*(TOE[0]-r)*reach/n/(PETG_E*ARM_WIDTH*h**3/12)
        peak=max(peak,6*moment/(ARM_WIDTH*h*h))
    return travel,peak,load*lever*STRUT/2/inertia


def export():
    """Tabulate the foot curve used by the simulator and by loads.py."""
    with (RECORDS/'gear.csv').open('w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(['force_N','travel_mm','arm_MPa','strut_MPa'])
        for load in [0,.5,1,2,4,6,8,11]:
            out.writerow([load,*[round(v,4) for v in bending(load)]])


if __name__=='__main__':
    export()
    print(LENGTH,bending(4))
