"""Sensitivity to a load step. Thevenin sources, estimated loop impedances, no converter firmware."""

import csv
import json
import os
from pathlib import Path
import re
from subprocess import run

HERE=Path(__file__).resolve().parent
OUT=Path(os.getenv('S1_BOARD',HERE/'build'))/'eletrica'/'spice'
DATA=HERE/'records'
SPICE=os.environ.get('NGSPICE','ngspice')


def transient(name,source,resistance,inductance,cap,esr,idle,peak):
    file=OUT/(name+'.cir')
    file.write_text(f"""S1 / {name} / constant-current pulse, estimates in SI
V1 pack 0 {source}
R1 pack lead {resistance:.9f}
L1 lead bus {inductance}u
R2 bus cap {esr}
C1 cap 0 {cap}u
I1 bus 0 PULSE({idle} {peak} 500u 30u 30u 7m 50m)
.tran 0.5u 10m
.measure tran low MIN v(bus) FROM=0.5m TO=7.5m
.measure tran high MAX v(bus) FROM=7.5m TO=10m
.measure tran settled AVG v(bus) FROM=6m TO=7m
.end
""")
    job=run([SPICE,'-b',file.name],cwd=OUT,capture_output=True,text=True,check=True)
    outputs={key:float(value)for key,value in re.findall(r'^(low|high|settled)\s*=\s*([-+.\deE]+)',job.stdout,re.M)}
    assert len(outputs)==3,job.stdout[-780:]
    assert abs(outputs['settled']-(source-resistance*peak))<.0001
    return dict(test=name,source_V=source,R_loop_mohm=round(1000*resistance,2),L_uH=inductance,
                C_uF=cap,ESR_mohm=round(1000*esr),idle_A=idle,pulse_A=peak,
                min_V=outputs['low'],loaded_V=outputs['settled'],max_after_V=outputs['high'])


def test():
    models=json.loads((DATA/'campaign.json').read_text())['models']
    # The upper harness budget uses a 450 mm return loop of AWG 18 and a 2 milliohm shunt.
    harness=.45*.0209428+.012+.002
    for tag,model in models.items():
        current=round(model['missions']['standard']['busPeak'],4)
        for cell,r,name in [(12.6,.045,'fresh'),(11.1,.045,'reference'),(11.1,.100,'aged'),(10.5,.100,'low')]:
            yield transient(tag+'_'+name,cell,r+harness,.5,470,.035,.25,current)
    for code,cap,base,load in [('rotor',220,.34,1.92),('module',470,.65,2.68)]:
        for resistance,label in [(.045,'nominal'),(.1,'resistive')]:
            yield transient(code+'_'+label,5.,resistance,1.0,cap,.042,base,load)


if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    rows=list(test())
    with (DATA/'power.csv').open('w',newline='') as stream:
        wr=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n')
        wr.writeheader()
        wr.writerows(rows)
    for row in rows:
        print(row['test'],row['min_V'],row['loaded_V'],row['max_after_V'])
