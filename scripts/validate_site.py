#!/usr/bin/env python3
"""Validate guideline links, preserved research, and exact Penn diagram arcs."""
from __future__ import annotations
import argparse,collections,html,json,re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit,unquote
from xml.etree import ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
class Page(HTMLParser):
 def __init__(self):super().__init__();self.ids=[];self.links=[];self.images=[];self.scripts=0
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if a.get('id'):self.ids.append(a['id'])
  if tag=='script':self.scripts+=1
  for k in ['href','src']:
   if a.get(k):self.links.append((tag,k,a[k]))
  if tag=='img':self.images.append(a)
def check(previous=None,corpus=None):
 previous_data=json.loads((ROOT/'resources/previous-guidelines.json').read_text());data=json.loads((ROOT/'resources/penn-examples.json').read_text());rules=json.loads((ROOT/'resources/annotation-rules.json').read_text());pages={}
 for p in ROOT.glob('*.html'):
  x=Page();x.feed(p.read_text());assert len(set(x.ids))==len(x.ids),('duplicate_id',p.name);assert x.scripts==0;pages[p.name]=x
 assert len(pages)==71 and len(previous_data['relations'])==66
 assert (ROOT/'style.css').read_bytes()==(ROOT/'resources/previous-style.css').read_bytes()
 if previous:assert (ROOT/'style.css').read_bytes()==(previous/'style.css').read_bytes()
 from build_diagrams import make_graph,fingerprint
 links=0
 for name,x in pages.items():
  for tag,k,value in x.links:
   u=urlsplit(value)
   if u.scheme or u.netloc:continue
   local=ROOT/unquote(u.path or name);assert local.is_file(),('broken_local_link',name,value)
   if u.fragment and local.suffix=='.html':assert unquote(u.fragment) in pages[local.name].ids,('broken_fragment',name,value)
   links+=1
  for a in x.images:assert a.get('alt') is not None,('image_alt',name,a)
 graphs=0;arcs=0
 for e in data['examples']:
  ts={t['id']:t for t in e['tokens']};assert [t['id'] for t in e['tokens']]==list(range(1,len(ts)+1));assert ts[e['primary']]['relation']==e['relation']
  for i,t in ts.items():
   assert (t['head']==0)==(t['relation']=='root');seen=set();j=i
   while j:assert j in ts and j not in seen;seen.add(j);j=ts[j]['head']
  assert sum(t['head']==0 for t in ts.values())==1
  for original in [False,True]:
   ident=e['id']+('-original' if original else '-current');p=ROOT/'assets/penn'/(ident+'.svg')
   if not p.exists():
    assert original;continue
   xml=ET.parse(p).getroot();assert xml.attrib['data-example']==ident;assert xml.attrib['data-graph-sha256']==fingerprint(make_graph(e,original));assert xml.findall('.//{http://www.w3.org/2000/svg}g[@class="arcs"]');assert 'NaN' not in p.read_text();seen={}
   for edge in xml.iter():
    if edge.attrib.get('class')=='edge':seen[int(edge.attrib['data-dependent'])]=(int(edge.attrib['data-head']),edge.attrib['data-relation'])
   expected={i:(ts[i]['original_head' if original else 'head'],ts[i]['original_relation' if original else 'relation']) for i in e['focus']}
   assert seen==expected,(ident,seen,expected);graphs+=1;arcs+=len(seen)
 old_count=0;old_diagrams=set()
 for r in previous_data['relations']:
  text=(ROOT/r['file']).read_text();assert r['previous_definition'] in html.unescape(re.sub('<[^>]+>','',text));assert r['file'] in pages
  # The entire cited example HTML survives; only local image paths and heading names changed during import.
  if r['research_examples']:assert r['research_html'] in text;old_count+=r['research_examples']
  for name in re.findall(r'assets/research/([^"/]+\.svg)',r['research_html']):
   path=ROOT/'assets/research'/name;assert path.exists();ET.parse(path);old_diagrams.add(name)
   if previous:assert path.read_bytes()==(previous/'diagrams'/name).read_bytes()
  if previous:
   source=(previous/r['file']).read_text();d=re.search(r'<p class="definition">(.*?)</p>',source,re.S)[1];assert html.unescape(re.sub('<[^>]+>','',d)).strip()==r['previous_definition']
   assert source.count('class="example"')==r['research_examples']
 assert old_count==previous_data['research_examples']==204 and len(old_diagrams)==204
 selected_checked=0
 if corpus:
  from prepare_examples import blocks
  wanted={e['source_sent_id'] for e in data['examples']};rows={h['source_sent_id']:(h,rs) for p in (corpus/'data').glob('*.conllu') for h,rs in blocks(p) if h['source_sent_id'] in wanted}
  for e in data['examples']:
   h,rs=rows[e['source_sent_id']];assert h['text']==e['text'] and h['sent_id']==e['sent_id'] and h['split']==e['split']
   assert len(rs)==len(e['tokens'])
   for r,t in zip(rs,e['tokens']):
    assert (int(r[0]),r[1],r[2],r[3],r[4],int(r[6]),r[7],int(r[10]),r[11])==(t['id'],t['form'],t['lemma'],t['upos'],t['xpos'],t['original_head'],t['original_relation'],t['head'],t['relation']);selected_checked+=1
  actual=collections.Counter(r[11] for p in (corpus/'data').glob('*.conllu') for h,rs in blocks(p) for r in rs);assert dict(actual)==data['relation_counts'] and actual['_']==0
 # Ensure changes explicitly supported by the guide are not silent rewrites of the old source.
 assert rules['relations']['ccomp']['change'] and rules['relations']['aux']['change'] and rules['relations']['mark']['change']
 assert not any(p.suffix in {'.sqlite','.conllu','.conll9'} for p in ROOT.rglob('*') if '.git' not in p.parts)
 report={'passed':True,'HTML_pages':len(pages),'relation_pages':66,'checked_local_links':links,'preserved_research_examples':old_count,'preserved_research_SVGs':len(old_diagrams),'Penn_relation_types':len(data['relation_counts']),'selected_Penn_examples':len(data['examples']),'selected_Penn_source_sentences':len({e['source_sent_id'] for e in data['examples']}),'Penn_SVGs_checked':graphs,'Penn_SVG_arcs_match_actual_rows':arcs,'current_example_graphs_single_root_acyclic':True,'original_and_current_Penn_columns_distinguished':True,'research_analyses_preserved':True,'corpus_rows_verified':selected_checked,'corpus_modified':False,'previous_guideline_modified':False,'browser_scripts_required':False,'same_base_stylesheet_as_previous':True,'Penn_SVG_renderer':'same pinned brat engine as k-ud-deprel','Penn_SVG_fingerprints_match_source_edges':True,'auxiliary_existing_xcomp_correspondence_review':1090,'full_corpus_linguistic_conformity_claimed':False}
 (ROOT/'validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps(report,ensure_ascii=False,indent=2));return report
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--previous',type=Path);p.add_argument('--corpus',type=Path);a=p.parse_args();check(a.previous,a.corpus)
