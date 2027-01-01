"""First-order load screening. Positive pin capture assumes load sharing in double shear."""

import csv
import json
from math import pi,hypot,sqrt
from pathlib import Path

HERE=Path(__file__).resolve().parent
DATA=HERE/'records'


def read_rows(name):
    with (DATA/name).open() as stream:
        return list(csv.DictReader(stream))


def sample(model,case,flight):
    suffix='-mt' if model=='mt' else ''
    data=read_rows('mass'+suffix+'.csv')
    omega=flight['wingRpmMax']*pi/30
    def force(a):
        return tuple(float(a[x])*float(a['grams'])*1e-6*omega**2 for x in ('x_mm','y_mm'))
    def result(rows):
        x,y=zip(*map(force,rows))
        return hypot(sum(x),sum(y))
    def selection(codes):
        return result(r for r in data if r['code'] in codes.split())
    def pin_shear(f,d):
        return f/(.5*pi*d*d)
    wing=[r for r in data if r['frame']=='wing']
    pull=sum(force(r)[0] for r in wing)
    ribs=sum(force(r)[0] for r in wing if r['code'] not in ('A01','A07','A12','W10','A08','A09'))
    mount='M1 M1R H1 D02 P1 D04 RPM'
    power=selection(mount)
    pack=selection('BT1 T3 T04 T05')
    tray=selection('T4 T06 T07 ESC U1 U2 U8 U3 U4')
    # Carbon tube, 10 x 9 mm, shared by spar, arm and booms.
    area,wall=pi*(10**2-9**2)/4,.5
    modulus=pi*(10**4-9**4)/32/10
    spar=1000*flight['sparMoment']/modulus
    # Thrust and the pull of the offset motor bend the arm at its root. The gyroscopic pair twists it.
    arm=next(-float(r['x_mm']) for r in data if r['code']=='P1')-31
    axis=next(float(r['y_mm']) for r in data if r['code']=='D01')
    offset=sum(-force(r)[0]*abs(float(r['y_mm'])-axis) for r in data if r['code'] in mount.split())
    twist=1000*flight['gyroMax']
    arm_stress=hypot((flight['maxThrust']*arm+offset)/modulus+power/area,sqrt(3)*twist/(2*modulus))
    def bearing(f,couple=0):
        return hypot(f/2,couple/(10-wall))/(wall*2)
    root=selection(mount+' D01 D03 D06 F01')
    top=flight['peakFoot']
    curve=[{k:float(v) for k,v in row.items()} for row in read_rows('gear.csv')]
    def foot(name):
        for prior,point in zip(curve,curve[1:]):
            if top<=point['force_N']:
                share=(top-prior['force_N'])/(point['force_N']-prior['force_N'])
                return prior[name]+share*(point[name]-prior[name])
        return None
    total_mass=sum(float(r['grams'])for r in data)
    assert abs(total_mass-flight['weight'])<.01,(total_mass,flight['weight'])
    assert abs(flight['tip']-.514*omega)<.02
    return dict(model=model,mission=case,wing_rpm=flight['wingRpmMax'],prop_rpm=flight['rpmProp'],
                tip_mps=flight['tip'],peak_lift_N=flight['peakLift'],wing_pull_N=pull,
                A08_shear_MPa=pin_shear(pull,2),A08_bearing_MPa=bearing(pull),
                ribs_N=ribs,A11_shear_MPa=pin_shear(ribs,1.2),
                spar_axial_MPa=pull/area,spar_bending_MPa=spar,
                mount_radial_N=power,D03_bearing_MPa=bearing(power,twist),C02_bearing_MPa=bearing(root,twist),
                T09_bearing_MPa=bearing(max(pack,tray)),gyro_Nm=flight['gyroMax'],arm_MPa=arm_stress,
                thrust_N=flight['maxThrust'],pack_N=pack,tray_N=tray,
                joint_N=flight['forceMax'],yaw_drive_mNm=flight['yawDriveMax'],
                vertical_per_foot_static_N=total_mass*9.81/4000,peak_foot_N=top,
                L1_MPa=foot('arm_MPa'),L2_MPa=foot('strut_MPa'),upper_peak_A=flight['busPeak'],
                upper_peak_shunt_W=flight['busPeak']**2*.002,adc_2s_full_V=8.4*33/133,
                hover_3s_W=flight['upperWh']*60 if case=='hover60' else None,
                hover_2s_W=flight['lowerWh']*60 if case=='hover60' else None,
                projected_minutes=min(.8*11.1*.65/flight['upperWh'],.8*7.4*.45/flight['lowerWh']) if case=='hover60' else None)


def screen():
    campaign=json.loads((DATA/'campaign.json').read_text())
    for model,aircraft in campaign['models'].items():
        for case in ['standard','touch','hover60']:
            yield sample(model,case,aircraft['missions'][case])
        for row in read_rows('trials.csv'):
            if row['model']==model and row['series']=='sprint' and row['value']=='4.5/3':
                yield sample(model,'sprint', {k:float(v) for k,v in list(row.items())[4:]})


if __name__=='__main__':
    rows=list(screen())
    with (DATA/'loads.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow({k:round(v,5) if isinstance(v,float) else v for k,v in row.items()})
            if row['mission']=='standard':
                print(row['model'],round(row['wing_pull_N'],1),round(row['spar_bending_MPa'],1),round(row['arm_MPa'],1),round(row['C02_bearing_MPa'],1),round(row['T09_bearing_MPa'],1),round(row['L1_MPa'] or 0,1))
