"""Assemble the local application without fetching third-party code."""
from pathlib import Path
import base64,sys,json,csv
import assets
root=Path(__file__).resolve().parent
def get(name):
 return (root/name).read_text()
def manual_replay():
 data=json.loads(get('controls.json'))
 with (root/'runs/eval_rapid.csv').open() as rows:
  data['exception']={k:float(v) for k,v in next(r for r in csv.DictReader(rows) if r['id']=='1107').items()}
 return json.dumps(data)
def bundle():
 scripts=['render','engine','flight','plots','sticks','input','settings','s1-results','results','extras','main']
 with (root/'ground.csv').open() as stream:
  ground=[{k:float(v) for k,v in row.items()} for row in csv.DictReader(stream)]
 parts=dict(CSS=assets.fonts()+get('app.css')+get('docs.css')+get('touch.css')+get('s1.css'),SCHEMA=get('fields.json'),PRESETS=get('presets.json'),KEYS=manual_replay(),REPORT=get('report.json') or '{}',
            GROUND=json.dumps(ground),BINARY=base64.b64encode((root/'engine.wasm').read_bytes()).decode('ascii'),
            EVIDENCE=assets.evidence(),S1_RESULTS=get('s1-results.html'),SCRIPT=assets.cad()+'\n'+'\n'.join(get(name+'.js') for name in scripts),DATA_PAGE=get('results.html'),METHOD=get('method.html'))
 text=get('page.html')
 for name,value in parts.items():text=text.replace('{{'+name+'}}',value)
 original=get('original.html')
 (root/'index.html').write_text(text)
 (root.parent/'index.html').write_text(text)
 (root.parent/'anterior.html').write_text(original)
 print(len(text),'chars')
 if '--install' in sys.argv:
  dst=root.parent/'prototypes'/'samara'
  dst.mkdir(parents=True,exist_ok=True)
  (dst/'anterior.html').write_text(original)
  (dst/'.next').write_text(text)
  (dst/'.next').replace(dst/'index.html')
if __name__=='__main__':bundle()
