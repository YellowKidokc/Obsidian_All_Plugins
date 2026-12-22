"""Local word discovery with explicit field-level caps."""
import re
from collections import defaultdict

def norm(v):
    return ' '.join(str(v or '').casefold().split())

def score(records,query,**filters):
    q=norm(query)
    if not q:return []
    result=[]
    for row in records:
        if any(v is not None and row.get(k)!=v for k,v in filters.items()):continue
        hits={}
        for tag in row['strong_tags']:
            phrase=norm(tag['tag'])
            if q==phrase:hits['exact_phrase']=100
            elif q in phrase:
                quality=len(q)/len(phrase)
                hits['strong_tag']=max(hits.get('strong_tag',0),75*tag['weight']*quality)
        if 'exact_phrase' in hits:hits.pop('strong_tag',None)
        for key,weight in [('title',50),('essence',35),('descriptors',12),('alt_text',10),('filename',2)]:
            vals=row.get(key,[])
            if any(q in norm(v) for v in (vals if isinstance(vals,list) else [vals])):hits[key]=weight
        if hits:result.append(dict(row,matched_fields=hits,score=sum(hits.values())))
    return sorted(result,key=lambda r:-r['score'])

def aggregate(rows):
    ess,tags=defaultdict(set),defaultdict(set)
    terms=set()
    for row in rows:
        row.update(metadata_review='ai_candidate',visibility='research')
        if not row['essence'].strip() or not row['strong_tags'] or not isinstance(row['descriptors'],list):
            raise ValueError('Incomplete word matrix')
        ess[norm(row['essence'])].add(row['paper_id'])
        terms.update(norm(t) for t in row['descriptors'])
        for tag in row['strong_tags']:
            if not 0<=tag['weight']<=1:raise ValueError('Invalid strong-tag weight')
            tags[norm(tag['tag'])].add(row['paper_id'])
    repeated=lambda d:{k:sorted(v) for k,v in d.items() if len(v)>1}
    return dict(duplicate_essences=repeated(ess),recurring_tags=repeated(tags),unassigned=sorted(terms-tags.keys()))
