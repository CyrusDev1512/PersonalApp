from pathlib import Path
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
import html
import json
import re
import difflib
import sys
from collections import Counter

sys.stdout.reconfigure(encoding='utf-8')
BASE=Path(r'C:\Users\sepni\OneDrive\Desktop\2026-10-17\oc')
NEW=Path(r'D:\Download\Biểu đồ không có tiêu đề (1).drawio')
OLD=BASE/'outputs'/'So_do_Shop_MB_KhoMMO.drawio'

class Plain(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts=[]
    def handle_starttag(self, tag, attrs):
        if tag.lower()=='br': self.parts.append('\n')
    def handle_endtag(self,tag):
        if tag.lower() in ('div','p','li'): self.parts.append('\n')
    def handle_data(self,text): self.parts.append(text)

def plain(text):
    p=Plain(); p.feed(text or '')
    return '\n'.join(re.sub(r'\s+',' ',line).strip() for line in ''.join(p.parts).splitlines() if line.strip())

def read(path):
    doc=ET.parse(path).getroot()
    cells=doc.findall('.//mxCell')
    nodes={}
    edges=[]
    for c in cells:
        item=dict(id=c.get('id'),text=plain(c.get('value')),style=c.get('style',''))
        if c.get('vertex')=='1':
            g=c.find('mxGeometry')
            item['geometry']={k:float(g.get(k,'0')) for k in ('x','y','width','height')}
            nodes[item['id']]=item
        elif c.get('edge')=='1':
            item.update(source=c.get('source'),target=c.get('target'))
            edges.append(item)
    return dict(nodes=nodes,edges=edges)

old,new=read(OLD),read(NEW)
def norm(s): return re.sub(r'\s+',' ',s).strip().casefold()
mapping={};used=set();scores={}
for new_id,n in new['nodes'].items():
    candidates=[(oid,o) for oid,o in old['nodes'].items() if oid not in used and norm(o['text'])==norm(n['text'])]
    if candidates:
        oid,o=candidates[0];mapping[new_id]=oid;used.add(oid);scores[new_id]=1
unmatched=[(difflib.SequenceMatcher(None,norm(n['text']),norm(o['text'])).ratio(),nid,oid)
           for nid,n in new['nodes'].items() if nid not in mapping
           for oid,o in old['nodes'].items() if oid not in used]
for score,nid,oid in sorted(unmatched,reverse=True):
    if score>=.40 and nid not in mapping and oid not in used:
        mapping[nid]=oid;used.add(oid);scores[nid]=round(score,3)

text_changes=[];moves=[]
for nid,oid in mapping.items():
    o,n=old['nodes'][oid],new['nodes'][nid]
    if norm(o['text'])!=norm(n['text']):
        text_changes.append(dict(old_id=oid,new_id=nid,score=scores[nid],before=o['text'],after=n['text']))
    if o['geometry']!=n['geometry']:
        moves.append(dict(id=oid,text=n['text'],before=o['geometry'],after=n['geometry']))
def edge_key(edge,translation=None):
    if translation:
        return (translation.get(edge['source'],edge['source']),translation.get(edge['target'],edge['target']))
    return (edge['source'],edge['target'])
old_edges=Counter(edge_key(e) for e in old['edges'])
new_edges=Counter(edge_key(e,mapping) for e in new['edges'])
def describe_edges(counter):
    result=[]
    for (a,b),count in counter.items():
        def node_text(key):
            return old['nodes'].get(key,new['nodes'].get(key,{})).get('text',key)
        result.append(dict(source=node_text(a),target=node_text(b),count=count))
    return result
edge_label_changes=[]
for edge in new['edges']:
    key=edge_key(edge,mapping)
    prior=next((e for e in old['edges'] if edge_key(e)==key),None)
    if prior and norm(prior['text'])!=norm(edge['text']):
        edge_label_changes.append(dict(source=old['nodes'].get(key[0],{}).get('text',key[0]),target=old['nodes'].get(key[1],{}).get('text',key[1]),before=prior['text'],after=edge['text']))
report=dict(counts=dict(old_nodes=len(old['nodes']),new_nodes=len(new['nodes']),old_edges=len(old['edges']),new_edges=len(new['edges'])),
            text_changes=text_changes,added_nodes=[n for nid,n in new['nodes'].items() if nid not in mapping],
            removed_nodes=[n for oid,n in old['nodes'].items() if oid not in used],
            edges_added=describe_edges(new_edges-old_edges),edges_removed=describe_edges(old_edges-new_edges),
            edge_label_changes=edge_label_changes,geometry_changes=moves)
(BASE/'work'/'edited-drawio-comparison.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
(BASE/'work'/'edited-drawio-parsed.json').write_text(json.dumps(new,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False,indent=2))
