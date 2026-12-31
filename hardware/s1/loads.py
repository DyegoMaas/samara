"""First-order load screening. Positive pin capture assumes load sharing in double shear."""

import csv
import json
from math import pi,hypot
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
    bridle=sum(force(r)[0] for r in wing if r['code'] not in ('A01','A07','W10','A08','A09'))
    power=selection('M1 M1R H1 D02 P1 D04 RPM')
    tether=selection('BT1')
    saddle=selection('T01 T02 T1 T2 T5 T08 T09 T3 T4 T03 T04 T05 T06 T07 BT1 ESC U1 U2 U3 U4 U8')
    area=pi*(10**2-8**2)/4
    second=pi*(10**4-8**4)/64
    bending=1000*flight['sparMoment']*5/second
    coupling=flight['gyroMax']*1000/16
    top=flight['peakFoot']
    curve=read_rows('d11.csv')
    def stress_at(load):
        prior=0.
        previous=0.
        for point in curve:
            f=-float(point['force_down'])
            stress=float(point['stress_peak'])
            if load<=f:
                return previous+(stress-previous)*(load-prior)/(f-prior)
            prior,previous=f,stress
        return None
    total_mass=sum(float(r['grams'])for r in data)
    assert abs(total_mass-flight['weight'])<.01,(total_mass,flight['weight'])
    assert abs(flight['tip']-.514*omega)<.02
    return dict(model=model,mission=case,wing_rpm=flight['wingRpmMax'],prop_rpm=flight['rpmProp'],
                tip_mps=flight['tip'],peak_lift_N=flight['peakLift'],wing_pull_N=pull,
                A08_shear_MPa=pin_shear(pull,2),A08_tube_MPa=pull/4,
                outer_parts_N=bridle,A11_shear_MPa=pin_shear(bridle,1.2),A11_tube_MPa=bridle/2.4,
                spar_axial_MPa=pull/area,spar_bending_MPa=bending,spar_gross_sum_MPa=bending+pull/area,
                mount_radial_N=power,gyro_Nm=flight['gyroMax'],pair_16mm_N=coupling,
                thrust_N=flight['maxThrust'],BT1_N=tether,saddle_N=saddle,
                joint_N=flight['forceMax'],yaw_drive_mNm=flight['yawDriveMax'],
                vertical_per_foot_static_N=total_mass*9.81/4000,peak_foot_N=top,
                D11_screen_MPa=stress_at(top),upper_peak_A=flight['busPeak'],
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
                print(row['model'],round(row['wing_pull_N'],1),round(row['outer_parts_N'],1),round(row['spar_gross_sum_MPa'],2))
