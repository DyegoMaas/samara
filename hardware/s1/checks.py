"""Interference checks on the bench geometry. Incidental contact is not material overlap."""

import itertools
from kit import mass, cg, inertia, corners, ORIGIN, rot, X, Y, Z
from assembly import assembly


def overlaps(a,b,tolerance=.002):
    return all(min(v,y)-max(u,x)>tolerance for u,v,x,y in zip(*a,*b))


def intersections(parts):
    boxes=[corners(p.body)for p in parts]
    for i,j in itertools.combinations(range(len(parts)),2):
        a,b=parts[i],parts[j]
        if not overlaps(boxes[i],boxes[j]):
            continue
        intersection=a.body.intersect(b.body)
        if intersection.Volume()>.001:
            yield a.code,b.code,intersection.Volume()


def describe(kit):
    print(kit.adjustment,len(kit.parts),len(kit.printed()))
    print('All',mass(kit.parts),cg(kit.parts))
    for group in [('rotor','wing','prop'), ('yaw','roll','camera'),('legs',)]:
        members=kit.select(*group)
        print(group,mass(members),cg(members),inertia(members,ORIGIN)/1e9)


def verify(kit):
    common=list(intersections(kit.parts))
    for a,b,volume in common:
        print('Overlap',a,b,round(volume,3),flush=True)
    if common:
        raise ValueError('Interference found')
    print('No solid overlaps above 0.001 mm³')


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--mt',action='store_true')
    kit=assembly(economy=parser.parse_args().mt)
    describe(kit)
    verify(kit)
