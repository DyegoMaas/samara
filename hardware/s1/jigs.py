"""Wing building tools. Not part of the aircraft or the flight mass."""

import math

from shapely.geometry import Polygon, Point, box
from shapely.geometry.polygon import orient

from kit import slab, on_bed, X, Z, rot
from wing import STATIONS, rib, section, thickness, station


def cradle(index):
    """Place marker circles against a common fence, with the V directly under the tube."""
    x=STATIONS[index]
    chord,_=section(x)
    height=30
    leading=-47
    us=[i/1000 for i in range(12,985,4)]
    bottom=[station(x,u,-thickness(u,chord)) for u in us]
    points=[(-y,height+z-.04) for _,y,z in bottom]
    start,end=points[0],points[-1]
    tail=end[0]+3
    shape=Polygon([(leading,0),(-1.8,0),(0,1.8),(1.8,0),(tail,0),(tail,4),
                   (end[0],4),*points[::-1],(leading,start[1])])
    for j in range(1+index//4):
        shape=shape.difference(Point(leading+4,8+6*j).buffer(1.8,quad_segs=24))
    # Keep ribs under the lower contour to give the jig a flat, tapeable footprint.
    perforated=shape
    for s in range(-38,math.floor(end[0])-6,18):
        clear=shape.buffer(-2.5).intersection(box(s,3,s+14,50))
        pocket=clear.buffer(-1.45).buffer(1.45)
        perforated=perforated.difference(pocket)
    assert perforated.is_valid and perforated.geom_type=='Polygon'
    solid=slab(orient(perforated.simplify(.015)),5)
    # Check printed rib profiles in the assembly frame, including the tolerances of both polylines.
    mounted=rot(rot(solid,X,90),Z,-90).translate((x+2.5,0,-height))
    actual=rib(x)
    gap=actual.distance(mounted)
    assert 0<gap<.06,(index,gap)
    assert actual.intersect(mounted).Volume()<1e-5
    print('W'+str(index+1),'jig clearance',round(gap,4),'mm')
    return on_bed(solid,(0,0,0))


def set_up():
    return {f'Q{3+i}':cradle(i*4) for i in range(3)}
