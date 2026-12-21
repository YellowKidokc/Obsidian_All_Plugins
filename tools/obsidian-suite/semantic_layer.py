"""Offline private edition. Offset units are Unicode code points in the unmarked article."""
import base64
import html
import json
import re
import zlib
from collections import defaultdict
from markdown_it import MarkdownIt
from jobs import sha

# Leave Markdown syntax, code, destinations, math and Obsidian comments intact.
PROTECTED = re.compile(
    r'^(?: {4}|\t| *\[[^\n]*?\]:| *\|).*?$|^ *(`{3,}|~{3,}).*?^ *\1 *$'
    r'|(`+)[^\n]*?\2|!?\[\[.*?\]\]|!?\[[^\n]*?\](?:\([^\n]*?\)|\[.*?\])?'
    r'|<!--.*?-->|%%.*?%%|<[^>\n]+>|\$\$.*?\$\$|\$[^\n$]+\$|https?://\S+|[#@][\w/-]+|\\.',
    re.M | re.S)
FIELDS = ('kind','role','type','claim_type','process','level','domain','predicate','operation','category','status')

def edition(article,title,tags,objects,papers):
    records=[]
    hits=defaultdict(list)
    protected=bytearray(len(article))
    for m in PROTECTED.finditer(article):
        protected[m.start():m.end()]=b'1'*(m.end()-m.start())
    paragraphs={}
    for m in re.finditer(r'\S.*?(?=\n\s*\n|\Z)',article,re.S):
        if not re.fullmatch(r'[-=*_\s]+',m[0]):
            paragraphs[f'P{len(paragraphs)+1:03}']=m.span()

    def add(source,data,term=None,paragraph=None,extra=()):
        if not isinstance(data,dict):return
        labels={source,*extra}
        for k in FIELDS:
            val=data.get(k)
            if isinstance(val,str) and 0<len(val)<=64:labels.add(k+'='+val)
        idx=len(records)
        records.append(dict(source=source,labels=sorted(labels),data=data))
        def place(start,end,mode):
            word=re.search(r'\w',article[start:end])
            if not word:return
            i=start+word.start()
            if protected[i] or (i and article[i-1].isalnum()):return
            hits[i].append(dict(record=idx,end=end,match=mode))
        quote=data.get('quote') or data.get('verbatim_quote')
        if isinstance(quote,str) and quote.strip():
            lo,hi=paragraphs.get(paragraph,(0,len(article))) if paragraph else (0,len(article))
            a=article.find(quote,lo,hi)
            if a>=0 and article.find(quote,a+1,hi)<0:place(a,a+len(quote),'quote')
        if isinstance(term,str) and 3<=len(term.strip())<=140:
            for m in re.finditer(r'(?<!\w)'+re.escape(term.strip())+r'(?!\w)',article,re.I):
                place(*m.span(),'lexical')

    for t in tags:
        add('concept',{k:v for k,v in t.items() if k!='raw'},t['label'],
            extra=['topic='+s.strip() for s in (t['topics'] or '').split(',') if s.strip()])
    for t in objects:
        meta=t.get('metadata',{})
        add('ontology',dict(t,quote=meta.get('quote')),t.get('label'),
            extra=['predicate='+e['predicate'] for e in meta.get('edges',[]) if e.get('predicate')])
    for slot,(result,occ) in sorted(papers.items()):
        for r in result.get('records',[]):
            if isinstance(r,dict):
                term=r.get('term')
                if isinstance(term,str):term=re.sub(r'\s+\(.*\)$','',term)
                add(slot,r,term)
        nodes={n['id']:n for n in result.get('nodes',[])}
        for n in nodes.values():add(slot,n,n.get('t'))
        for e in result.get('edges',[]):add(slot,e)
        for o in occ:
            node=nodes.get(o.get('object_id'))
            if node and o.get('paragraph_id') in paragraphs:
                add(slot,dict(o,node_kind=node.get('kind')),paragraph=o['paragraph_id'],
                    extra=['kind='+str(node['kind'])] if node.get('kind') else [])

    # Render with placeholders so manuscript HTML can never become executable.
    md=MarkdownIt('commonmark',{'html':False}).enable('table').disable('image')
    def render(s):
        return md.render(re.sub(r'<!--.*?-->|%%.*?%%','',s,flags=re.S))
    prefix='SEM'+sha(article)[:16]+'X'
    if prefix in article:raise ValueError('Reserved anchor collision')
    token=re.compile(prefix+r'(\d+)Z')
    def insert(mark):
        pieces=[]
        prev=0
        for i in sorted(hits):
            pieces.extend((article[prev:i],mark(i)))
            prev=i
        return ''.join(pieces)+article[prev:]
    def span(i):return f'<span data-sem="s{i}"></span>'
    baseline=render(article)
    def trial():return render(insert(lambda i:prefix+str(i)+'Z'))
    page=trial()
    # A marker must never change Markdown parsing or appear in an attribute.
    if token.sub('',page)!=baseline or re.search(r'<[^>]*'+prefix,page):
        for i in list(hits):
            single=render(article[:i]+prefix+article[i:])
            if single.replace(prefix,'')!=baseline or re.search(r'<[^>]*'+prefix,single):del hits[i]
        page=trial()
    if token.sub('',page)!=baseline or re.search(r'<[^>]*'+prefix,page):
        raise ValueError('Inline tags would change Markdown formatting')
    visible={int(m[1]) for m in token.finditer(page)}
    anchors={'s'+str(i):dict(start=i,refs=hits[i]) for i in sorted(visible)}
    payload=dict(version=1,layer='api',private=True,article_sha256=sha(article),records=records,anchors=anchors)
    data=json.dumps(payload,ensure_ascii=False,separators=(',',':')).replace('&',r'\u0026').replace('<',r'\u003c').replace('>',r'\u003e')
    packed=base64.b64encode(zlib.compress(data.encode())).decode()
    note=insert(lambda i:span(i) if i in visible else '')+'\n\n<!--semantic-layer-v1 '+packed+'-->\n'
    page=token.sub(lambda m:span(int(m[1])),page)
    document="""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>"""+html.escape(title)+""" · Private research</title>
<style>body{max-width:66ch;margin:6vh auto;padding:0 5vw 12vh;background:#fcfaf4;color:#302820;font:1.18rem/1.72 Georgia,serif}
h1,h2,h3{line-height:1.18;color:#66451c;margin-top:1.6em}h1{font-size:2.4em}
a{color:#725018}blockquote{border-left:3px solid #ba934e;margin:1em 0;padding-left:1.3em}
pre,table{display:block;overflow:auto}span[data-sem]{display:none}</style></head>
<body><article>"""+page+'</article><script type="application/json" id="semantic-layer-v1">'+data+'</script></body></html>\n'
    labels={label for a in anchors.values() for ref in a['refs'] for label in records[ref['record']]['labels']}
    return note,document,len(anchors),len(labels)
