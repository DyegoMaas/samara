"""Shared, offline assets for the flight deck and the mechanical inspector."""
from pathlib import Path
import base64
import csv
import json
from s1_trials import spread, failures

HERE=Path(__file__).resolve().parent
RECORDS=HERE.parent/'hardware'/'s1'/'records'


def encoded(path):
    return base64.b64encode(path.read_bytes()).decode('ascii')


def fonts():
    license=(HERE/'fonts/LICENSE').read_text()
    output='/* '+license+' */\n'
    for weight in [500,600,700]:
        font=encoded(HERE/f'fonts/barlow-latin-{weight}-normal.woff2')
        output+=f"@font-face{{font-family:Barlow;src:url(data:font/woff2;base64,{font}) format('woff2');font-weight:{weight};font-display:swap}}\n"
    return output


def models():
    units={}
    for name,suffix,motor in [('rs','','RS2205S'),('mt','-mt','MT2204')]:
        units[name]=dict(motor=motor,params=json.loads((HERE/f's1{suffix}.json').read_text()),
                         **json.loads((RECORDS/f'dimensions{suffix}.json').read_text()))
    return json.dumps(units,ensure_ascii=False)


def add_bench(data):
    """Only ship playback metrics. The browser recalculates the flight on demand."""
    points = 0
    with (RECORDS/'bench.csv').open() as stream:
        for row in csv.DictReader(stream):
            model, series, status = (row.pop(k) for k in ('model','series','status'))
            metrics = {k:float(v) for k,v in row.items()}
            result = {k:round(metrics[k],6) for k in ('value','end','time','vCruise','acc','brake','moveDz',
                                                     'stop','dist','moveMax','moveCross','weight','armBack')}
            result.update(status=status,missed=failures(metrics) if status=='outside' else [])
            data['models'][model]['sweep'].setdefault(series,[]).append(result)
            points += 1
    data['bench'] = points
    with (RECORDS/'time_steps.csv').open() as stream:
        for r in csv.DictReader(stream):
            sweep = data['models'][r['model']]['sweep'][r['series']]
            sample = next(t for t in sweep if t['value']==float(r['delay']))
            if (sample['status'],sample['end'])!=(r['status'],float(r['end'])):
                sample['refinement'] = r['status']


def evidence():
    """Include only the quantities needed for replay and the on-device comparison."""
    data=json.loads((RECORDS/'campaign.json').read_text())
    for model in data['models'].values():
        model['missions']={k:model['missions'][k] for k in ('standard','hover60')}
        series={}
        for key in ('load_g','gust_ms','camera_dps','power_W','offset_mm','range_mm','drag_uNms','sprint'):
            rows=model['sweep'][key]
            series[key]=[{k:(round(v,6) if isinstance(v,float) else v) for k,v in row.items()
                         if k not in ('moveLimited','mainPeak','sat')} for row in rows]
        model['sweep']=series
    add_bench(data)
    study=json.loads((RECORDS/'qualification.json').read_text())
    holdout=study['sets']['holdout']
    data['holdout']=holdout
    with (RECORDS/'qualification.csv').open() as f:
        failures=[r for r in csv.DictReader(f) if r['series']=='holdout' and
                  r['controller']=='selected' and r['status']=='interrupted']
    if failures:
        worst=max(failures,key=lambda r:float(r['maxCompression']))
        i=int(worst['value'])
        draw=spread(holdout['seed'],study['samples'])[i]
        assert draw['seed']==int(float(worst['seed']))
        data['example']=dict(index=i,draw=draw,model=worst['model'],end=int(float(worst['end'])),
                             stroke=float(worst['maxCompression']),impact=float(worst['maxImpact']))
    return json.dumps({k:v for k,v in data.items() if k!='bounds'},separators=(',',':'))


def cad():
    return ((HERE/'cad.js').read_text()+'\n'+(HERE/'surface.js').read_text()+'\n'+(HERE/'weigh.js').read_text()+
            '\nconst builds='+models()+
            '\nconst jet=makeCad('+(HERE/'parts.json').read_text()+",'"+encoded(HERE/'parts.bin')+"','"+encoded(HERE/'paint.wasm')+"')\n")
