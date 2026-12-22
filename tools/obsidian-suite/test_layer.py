"""Exercise the packaged renderer in isolated mode with no network."""
import base64,json,re,sys,zlib
from pathlib import Path
sys.path.insert(0,str(Path(sys.argv[1]).resolve()/'plugins/typed-links/engine'))
import jobs
from semantic_layer import edition
from reading_copy import write_copy
import tempfile

body='# Grace\n\n**Grace** means a gift. More grace.\n\n`Grace` [Grace](https://example.org/Grace)\n\n~~~\nGrace\n~~~\n\n%%hidden%%'
tags=[dict(kind='Term',uid='x',label='Grace',parent='',topics='Test'),
      dict(kind='Idea',uid='y',label='</script><script>alert(1)</script>',parent='',topics='Test')]
papers={'API_02_DEFINITIONS':({'records':[{'term':'Grace','quote':'Grace'},
              {'quote':'a gift.'},{'quote':'invented'}]},[])}
note,page,count,labels=edition(body,'Test',tags,[],papers)
marked,blob=note.split('\n\n<!--semantic-layer-v1 ')
layer=json.loads(zlib.decompress(base64.b64decode(blob.split('-->')[0])))
assert layer==json.loads(page.split('id="semantic-layer-v1">')[1].split('</script>')[0])
marker=r'<span data-sem="(s\d+)"></span>'
assert count==4 and re.sub(marker,'',marked)==body
assert re.findall(marker,marked)==re.findall(marker,page)==list(layer['anchors'])
assert '<script>' not in page and 'hidden%%' not in page
for key,a in layer['anchors'].items():
    assert key=='s'+str(a['start'])
    for r in a['refs']:
        assert body[a['start']:r['end']].lower() in ('grace','a gift.')
        assert r['record'] not in (1,4)
        if r['record']==2:assert r['match']=='lexical'
with tempfile.TemporaryDirectory() as t:
    for filename,content in [('Tagged.md',note),('Tagged.private.html',page)]:
        path=write_copy(Path(t)/filename,content)
        path.write_text('Edited')
        assert write_copy(path,content)!=path and path.read_text()=='Edited'
print('PASS hidden tag roundtrip, overlaps, protected syntax, ambiguous quotations, injection and edit protection')
