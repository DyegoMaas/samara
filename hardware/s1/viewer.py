"""Pack the same offline CAD mesh into the assembly inspector and the flight deck."""

from pathlib import Path
import json
import re
import sys

HERE=Path(__file__).resolve().parent
HOME=HERE.parents[1]
LAB=HOME/'lab'
sys.path.insert(0,str(LAB))
import assets


def icon(paths):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="18" height="18" '
            'fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8">'
            f'<path d="{paths}"/></svg>')


def theme():
    source=(LAB/'page.html').read_text()
    logo=re.search(r'<svg width="38".*?</svg>',source).group()
    favicon=re.search(r'<link rel="icon".*?>',source).group()
    styles=assets.fonts()+'\n'+(LAB/'app.css').read_text().splitlines()[0]
    return dict(ICON=favicon, LOGO=logo, STYLE=styles,
                DOWN=icon('M12 3v12m-5-5 5 5 5-5M4 15v5h16v-5'),
                LAYERS=icon('m3 7 9-4 9 4-9 4-9-4zm0 5 9 4 9-4M3 17l9 4 9-4'),
                FIT=icon('M3 9V3h6m6 0h6v6m0 6v6h-6m-6 0H3v-6M9 9h6v6H9Z'),
                RESET=icon('M3 11a9 9 0 1 1 2 7M3 4v7h7'))


def build():
    fields=theme()
    fields['STYLE']+='\n'+(HERE/'inspector.css').read_text()
    fields['APP']=(assets.cad()+'\nconst scaleBinary="'+assets.encoded(LAB/'engine.wasm')+'"'
                   +'\nconst supply='+(HERE/'records/supply.json').read_text()
                   +'\n'+(HERE/'pattern.js').read_text()+'\n'+(HERE/'inspector.js').read_text())
    page=(HERE/'inspector.html').read_text()
    for key,value in fields.items():
        page=page.replace('{{'+key+'}}',value)
    target=HOME/'projeto.html'
    target.write_text(page)
    print(target.name, target.stat().st_size)


if __name__=='__main__':
    build()
