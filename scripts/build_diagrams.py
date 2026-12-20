#!/usr/bin/env python3
"""Render exact Penn arcs with the same pinned brat engine as k-ud-deprel."""
from __future__ import annotations
import argparse,concurrent.futures,hashlib,json,subprocess
from pathlib import Path
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
CACHE=ROOT/'.cache/ud-diagrams'

def fingerprint(graph):
 return hashlib.sha256(json.dumps({k:v for k,v in graph.items() if k!='fingerprint'},ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def make_graph(example,original=False):
 ts={t['id']:t for t in example['tokens']};hf='original_head' if original else 'head';rf='original_relation' if original else 'relation'
 endpoints=set(example['focus']);edges=[]
 for i in example['focus']:
  h=ts[i][hf];endpoints.add(h)
  edges.append({'dependent_id':i,'head_id':h,'relation':ts[i][rf],'dependent':ts[i]['form']+'_'+str(i),'head':(ts[h]['form'] if h else 'ROOT')+'_'+str(h)})
 positive=[j for j in endpoints if j];lo,hi=min(positive),max(positive)
 nodes=([0] if 0 in endpoints else [])+list(range(lo,hi+1));tokens=[];entities=[];entity_ids={};offset=0
 for j,i in enumerate(nodes,1):
  word=ts[i]['form'] if i else 'ROOT';end=offset+len(word.encode('utf-16-le'))//2;ident='T'+str(j)
  entities.append([ident,'token',[[offset,end]]]);entity_ids[str(i)]=ident;tokens.append({'id':i,'form':word});offset=end+1
 relations=[['R'+str(j),e['relation'],[['arg1',entity_ids[str(e['head_id'])]],['arg2',entity_ids[str(e['dependent_id'])]]]] for j,e in enumerate(edges,1)]
 graph={'id':example['id']+('-original' if original else '-current'),'sentence':example['text'],'source_sent_id':example['source_sent_id'],'displayed_token_range':[lo,hi],'tokens':tokens,'edges':edges,'entity_ids':entity_ids,'data':{'text':' '.join(t['form'] for t in tokens),'entities':entities,'relations':relations}}
 graph['fingerprint']=fingerprint(graph);return graph

def collect(corpus='penn'):
 data=json.loads((ROOT/('resources/'+corpus+'-examples.json')).read_text());out=[]
 for e in data['examples']:
  out.append(make_graph(e))
  if any(t['head']!=t['original_head'] or t['relation']!=t['original_relation'] for t in e['tokens'] if t['id'] in e['focus']):out.append(make_graph(e,True))
 return out

def ensure_assets():
 manifest=json.loads((ROOT/'scripts/renderer-assets.json').read_text());root=CACHE/'renderer';url='https://raw.githubusercontent.com/XDDz123/chinese-dependency-parsing-benchmark/'+manifest['commit']+'/'
 def one(item):
  name,digest=item;p=root/name
  if p.exists() and hashlib.sha256(p.read_bytes()).hexdigest()==digest:return
  p.parent.mkdir(parents=True,exist_ok=True)
  raw=subprocess.check_output(['curl','--fail','--location','--silent','--show-error','--max-time','45',url+name])
  if hashlib.sha256(raw).hexdigest()!=digest:raise ValueError('Renderer asset differs from the pinned source: '+name)
  tmp=p.with_suffix(p.suffix+'.download');tmp.write_bytes(raw);tmp.replace(p)
 with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:list(pool.map(one,manifest['sha256'].items()))
 return root

def check(graphs=None,corpus='penn'):
 graphs=graphs or collect(corpus);seen=0
 for g in graphs:
  p=ROOT/('assets/'+corpus)/(g['id']+'.svg');r=ET.parse(p).getroot()
  assert r.attrib['data-example']==g['id'] and r.attrib['data-graph-sha256']==g['fingerprint']
  assert int(r.attrib['data-edge-count'])==len(g['edges']) and 'NaN' not in p.read_text()
  actual={int(n.attrib['data-dependent']):(int(n.attrib['data-head']),n.attrib['data-relation']) for n in r.iter() if n.attrib.get('class')=='edge'}
  assert actual=={e['dependent_id']:(e['head_id'],e['relation']) for e in g['edges']}
  assert r.findall('.//{http://www.w3.org/2000/svg}g[@class="arcs"]')
  seen+=len(actual)
 report={'renderer':'brat; identical pinned engine and SVG stylesheet to k-ud-deprel','renderer_commit':json.loads((ROOT/'scripts/renderer-assets.json').read_text())['commit'],corpus.upper()+'_diagrams':len(graphs),'arcs':seen,'exact_HEAD_and_DEPREL_preserved':True,'original_token_IDs_preserved_in_metadata':True}
 (ROOT/'resources/diagram-style-validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps(report,ensure_ascii=False,indent=2));return report

def build(check_only=False):
 reports={}
 for corpus in ['penn','klue']:
  graphs=collect(corpus)
  if not check_only:
   CACHE.mkdir(parents=True,exist_ok=True);payload=CACHE/(corpus+'-graphs.json');payload.write_text(json.dumps(graphs,ensure_ascii=False)+'\n')
   renderer=ensure_assets();subprocess.run(['node',str(ROOT/'scripts/render_diagrams.cjs'),str(payload),str(renderer),str(ROOT/('assets/'+corpus))],check=True)
  reports[corpus]=check(graphs,corpus)
 report={**reports['penn'],'Penn_diagrams':reports['penn']['PENN_diagrams'],'KLUE_diagrams':reports['klue']['KLUE_diagrams'],'KLUE_arcs':reports['klue']['arcs'],'both_corpora_use_same_renderer':True}
 report.pop('PENN_diagrams',None)
 (ROOT/'resources/diagram-style-validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');return report
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');a=p.parse_args();build(a.check)
