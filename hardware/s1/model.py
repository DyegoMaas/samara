"""Build each variant once for the drawings, flight solver and clearance checks."""

import argparse
from assembly import assembly
from airframe import pack
from checks import verify
from meshes import save
from properties import export, header
from profile import export as defaults
from sweeps import run


def main(quick=False):
    designs=[]
    for tag in ('rs','mt'):
        kit=assembly(economy=tag=='mt')
        parameters=export(kit)
        designs.append(parameters)
        if not quick:
            verify(kit)
        save(kit,step=True)
        if not quick:
            run(tag)
    header(*designs)
    pack()
    defaults()


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--quick',action='store_true',help='Skip slow static and articulated checks.')
    main(parser.parse_args().quick)
