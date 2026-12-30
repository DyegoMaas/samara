"""Assemble only the offline study, final CSV files and reproducible sources."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import hashlib,json
root=Path(__file__).resolve().parent
dest=root.parent/'prototypes'/'samara'
dest.mkdir(exist_ok=True,parents=True)
files="""model.h maths.h plant.h gear.h pilot.h trim.h tests.h curves.h props.json fields.h fields.json
audit.cpp audit.log reference.cpp reference.log batch.cpp web.cpp presets.json ground.csv ground.py
curves.py fields.py study.py robust.py protocol.py longtest.py dashboard.py site.py
requirements.txt controls.cjs controls.json clearance.json delay.cjs delay.json check.cjs parity.log wasm.sh engine.wasm report.json
app.css docs.css touch.css sticks.js page.html method.html results.html main.js extras.js engine.js
flight.js input.js plots.js render.js results.js settings.js original.html package.py""".split()
for prop in json.loads((root/'props.json').read_text()):
 files.extend('refs/'+Path(url).name for url in prop['urls'])
jobs=json.loads((root/'report.json').read_text())['counts']
for name,count in jobs.items():
 rel='runs/eval_'+name+'.csv'
 with (root/rel).open() as stream:assert sum(1 for _ in stream)==count+1,name
 files.append(rel)
mapping={'lab/'+name:name for name in files}
mapping.update({'index.html':'index.html','anterior.html':'original.html'})
for name in ('README.md','AGENTS.md','docs/propulsao.md','docs/voos.md',
             'docs/imagens/manobra.png','docs/imagens/celular.png','docs/imagens/decolagem.png',
             'docs/imagens/papin-rouilly.png','docs/imagens/queda.png'):
 mapping[name]='../'+name
sha=[]
temp=root/'samara-laboratorio.tmp'
with ZipFile(temp,'w',compression=ZIP_DEFLATED,compresslevel=7) as z:
 for name,source in mapping.items():
  data=(root/source).read_bytes()
  z.writestr('samara/'+name,data)
  sha.append(hashlib.sha256(data).hexdigest()+'  '+name)
 z.writestr('samara/SHA256SUMS','\n'.join(sha)+'\n')
with ZipFile(temp) as z:assert z.testzip() is None
print(len(mapping),'files,',sum(jobs.values()),'cases,',temp.stat().st_size,'bytes')
temp.replace(dest/'samara-laboratorio.zip')
