"""Stamp the Google Tag Manager snippet onto every published HTML page.

The container ID lives in one place: the repo-root file GTM_CONTAINER_ID.
Change that one line, then run:

  python3 web/stamp_gtm.py
"""
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
TOP = HERE.parent
ID_FILE = TOP / 'GTM_CONTAINER_ID'

HEAD_SNIPPET = '''<!-- Google Tag Manager -->
<script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':
new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],
j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src=
'https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);
}})(window,document,'script','dataLayer','{id}');</script>
<!-- End Google Tag Manager -->
'''

BODY_SNIPPET = '''<!-- Google Tag Manager (noscript) -->
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id={id}"
height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
<!-- End Google Tag Manager (noscript) -->
'''

HEAD_RE = re.compile(
    r'<!-- Google Tag Manager -->.*?<!-- End Google Tag Manager -->\n?',
    re.S)
BODY_RE = re.compile(
    r'<!-- Google Tag Manager \(noscript\) -->.*?<!-- End Google Tag Manager \(noscript\) -->\n?',
    re.S)

PAGES = [
    TOP / 'docs' / 'index.html',
    HERE / 'simulation.html',
    HERE / 'model.html',
    HERE / 'assembly.html',
]


def container_id():
    value = ID_FILE.read_text(encoding='utf-8').strip()
    if not re.fullmatch(r'GTM-[A-Z0-9]+', value):
        raise SystemExit(f'{ID_FILE} must contain one GTM-... id, got {value!r}')
    return value


def stamp(path, gtm_id):
    text = path.read_text(encoding='utf-8')
    text = HEAD_RE.sub('', text)
    text = BODY_RE.sub('', text)
    if text.lower().count('<head>') != 1 or text.lower().count('<body>') != 1:
        raise SystemExit(f'{path} needs exactly one <head> and one <body>')
    text = re.sub(r'(<head>\n?)', r'\1' + HEAD_SNIPPET.format(id=gtm_id), text, count=1, flags=re.I)
    text = re.sub(r'(<body>\n?)', r'\1' + BODY_SNIPPET.format(id=gtm_id), text, count=1, flags=re.I)
    path.write_text(text, encoding='utf-8')
    print(path.relative_to(TOP), gtm_id)


if __name__ == '__main__':
    gtm_id = container_id()
    for page in PAGES:
        stamp(page, gtm_id)
    import build
    docs = TOP / 'docs'
    script = lambda name: build.read(HERE / name).strip()
    build.build(HERE / 'simulation.html', docs / 'simulation.html', {'/*CORE*/': build.core(), '/*VIEW*/': script('arm-view.js'), '/*PAGE*/': script('sim-page.js')})
    build.build(HERE / 'model.html', docs / '3d-model.html', {'/*CORE*/': build.core(), '/*VIEW*/': script('arm-view.js'), '/*PAGE*/': script('model-page.js'), '/*PARTS*/': build.parts_info(), '{STEPS}': build.step_of_piece()})
    build.build(HERE / 'assembly.html', docs / 'assembly.html', {'/*CORE*/': build.core(), '/*VIEW*/': script('arm-view.js'), '/*PAGE*/': script('build-page.js'), '/*STEPS*/': script('steps.json')})
