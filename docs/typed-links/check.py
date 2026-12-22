# @sig who=gpt-61 date=2026-12-20 role=author
"""Read-only checker for a dedicated folder of typed-link Markdown notes."""
import argparse, hashlib, json, re, sys
from pathlib import Path
import yaml
from jsonschema import Draft202012Validator, FormatChecker, ValidationError

HERE = Path(__file__).resolve().parent
class Loader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        data = super().construct_mapping(node, deep)
        if len(data) != len(node.value):
            raise ValueError("duplicate YAML keys")
        return data

Loader.yaml_implicit_resolvers = {
    k:[x for x in v if not x[0].endswith(':timestamp')]
    for k,v in Loader.yaml_implicit_resolvers.items()}

schema = yaml.safe_load((HERE/'schema.yaml').read_text(encoding='utf-8-sig'))
Draft202012Validator.check_schema(schema)
validate = Draft202012Validator(schema, format_checker=FormatChecker()).validate

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def ontology():
    s = (HERE.parent/'MIND_MAP_ONTOLOGY.md').read_text(encoding='utf-8-sig')
    obj, edge = [r['properties'] for r in schema['oneOf']]
    groups = re.findall(r'^\| (\w+) \|', s.split('| Class | Objects |',1)[1].split('\n\n',1)[0], re.M)
    ops = re.search(r'`operation`: (.*)', s)
    require(set(groups)-{'Class'} == set(obj['class']['enum']), 'class vocabulary drift')
    require(set(s.split('## 2.')[1].split('```')[1].split()) == set(edge['type']['enum']), 'edge vocabulary drift')
    require(ops and ops[1].split(' | ') == edge['operation']['enum'], 'operation vocabulary drift')

def read(path):
    text = path.read_text(encoding='utf-8-sig')
    m = re.fullmatch(r'---\n(.*?)\n---\n(.*)', text, re.S)
    require(m, 'expected frontmatter')
    r = yaml.load(m[1], Loader=Loader)
    validate(r)
    require(path.stem == r['id'], 'filename must equal stable ID')
    signed = f"@sig who={r['author']} date={r['date']} role="
    require(re.match(re.escape(signed)+r'[\w-]+\s*$',m[2].strip().split('\n')[0]), 'missing or mismatched signature')
    return r,hashlib.sha256(text.encode()).hexdigest()

def gate(r,digest,receipts):
    if r['layer']=='api':
        return
    vote = receipts.get(r['id'],{})
    require(vote.get('sha256')==digest, 'missing or stale external review receipt')
    ballots = vote.get('votes',{})
    require(isinstance(ballots,dict) and ballots and r['reviewer'] in ballots and
            all(isinstance(v,str) and v.strip() and v.casefold()!=r['author'].casefold() for v in ballots) and
            set(ballots.values()) <= {'yes','no','unsure'} and 'yes' in ballots.values(), 'independent votes required')
    require(vote.get('independent_review') is True and
            vote.get('promoted_by')==r['promoted_by'] and vote.get('promoted_date')==r['promoted_date']
            and r['date']<=r['promoted_date'], 'promotion metadata mismatch')
    if set(ballots.values()) != {'yes'}:
        require(vote.get('ruling_by')=='david' and vote.get('ruling')=='approve', 'unresolved disagreement')

def graph(folder, receipts):
    ontology()
    rows,seen={},set()
    for path in sorted(folder.rglob('*.md')):
        try:
            r,digest=read(path)
            require(r['id'].casefold() not in seen,'duplicate ID')
            seen.add(r['id'].casefold())
            gate(r,digest,receipts)
            rows[r['id']]=r
        except (ValueError,ValidationError,yaml.YAMLError) as ex:
            raise ValueError(f'{path}: {str(ex).splitlines()[0]}') from ex
    require(rows,'no records')
    links=set()
    for e in rows.values():
        if e['record']!='edge':
            continue
        a,b=[rows.get(e[k][2:-2]) for k in ('from','to')]
        prefix=e['id']+': '
        require(a and b and a['record']==b['record']=='object',prefix+'unresolved endpoint')
        require(a!=b,prefix+'self link')
        key=(a['id'],e['type'],b['id'],e['layer'],e['source'],e['run_id'] if 'run_id' in e else '',e['review_status'])
        require(key not in links,prefix+'duplicate relationship')
        links.add(key)
        cross=f"{a['order']} -> {b['order']}" if a['order']!=b['order'] else None
        require(e.get('crossing')==cross,prefix+'wrong crossing, expected '+str(cross))
        if e['layer']=='framework':
            require(a['layer']==b['layer']=='framework',prefix+'proposal endpoint')
        if e.get('visibility')=='public':
            require(a.get('visibility')==b.get('visibility')=='public',prefix+'private endpoint')
    return rows

def trace(rows,key,mode='framework'):
    shown={k:r for k,r in rows.items() if mode=='research' or
           (r['layer']=='framework' and (mode!='public' or r.get('visibility')=='public'))}
    require(key in shown and shown[key]['record']=='object','object unavailable in this view')
    result={'outgoing':[],'incoming':[]}
    for e in shown.values():
        if e['record']!='edge':continue
        a,b=e['from'][2:-2],e['to'][2:-2]
        if a in shown and b in shown and key in (a,b):
            result['outgoing' if a==key else 'incoming'].append(
                [e['id'],e['type'],b if a==key else a,e['layer'],e['review_status']])
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder', type=Path)
    p.add_argument('--receipts',type=Path)
    p.add_argument('--trace')
    p.add_argument('--mode',choices=['public','framework','research'],default='framework')
    args=p.parse_args()
    try:
        receipts=json.loads(args.receipts.read_text(encoding='utf-8-sig')) if args.receipts else {}
        rows=graph(args.folder,receipts)
        print(json.dumps(trace(rows,args.trace,args.mode) if args.trace else
                         {'validated':len(rows),'framework':sum(r['layer']=='framework' for r in rows.values())},indent=2))
    except (ValueError,OSError,TypeError,AttributeError) as err:
        sys.exit(str(err))
