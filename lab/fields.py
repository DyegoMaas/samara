"""Generate the numeric interface shared by native batches, WASM and the data explorer."""
import json, re
from pathlib import Path
root=Path(__file__).parent
types={}
for name,path in [('Params','model.h'),('Trial','tests.h'),('Metrics','tests.h')]:
    body=(root/path).read_text().split('struct '+name+'{')[1].split('};')[0]
    types[name]={key:float(value) for key,value in re.findall(r'(\w+)\s*=([-0-9.]+)',body)}
(root/'fields.json').write_text(json.dumps(types,indent=2))
with (root/'fields.h').open('w') as f:
    print('#pragma once',file=f)
    for name,fields in types.items():
        print('static_assert(sizeof(%s)==%d*sizeof(double));'%(name,len(fields)),file=f)
        print('constexpr const char* %sNames[]={'%name+','.join('"'+n+'"' for n in fields)+'};',file=f)
        print('inline void encode(const %s &data,double* dst){'%name,file=f)
        for j,n in enumerate(fields):print(' dst[%d]=data.%s;'%(j,n),file=f)
        print('}',file=f)
        print('inline void decode(const double* src,%s &data){'%name,file=f)
        for j,n in enumerate(fields):print(' data.%s=src[%d];'%(n,j),file=f)
        print('}',file=f)
