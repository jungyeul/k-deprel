#!/usr/bin/env python3
"""Import the previous guideline and select actual Penn dependency examples."""
from __future__ import annotations
import argparse,collections,html,json,re,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def clean(x):return html.unescape(re.sub('<[^>]+>','',x)).strip()
def blocks(path):
 h={};rows=[]
 for l in path.open():
  if not l.strip():
   if rows:yield h,rows
   h={};rows=[]
  elif l.startswith('#'):
   m=re.match(r'#\s*([^=]+?)\s*=\s*(.*)',l.rstrip())
   if m:h[m[1].strip()]=m[2]
  else:rows.append(l.rstrip('\n').split('\t'))
 if rows:yield h,rows

def previous(source):
 data=[];diagrams=set()
 for p in sorted(source.glob('*.html')):
  s=p.read_text();m=re.search(r'<h1 class="relation-title"><code>(.*?)</code><span>(.*?)</span></h1>',s,re.S)
  if not m:continue
  tag,korean=m.groups();english=re.search(r'<p class="english"[^>]*>(.*?)</p>',s,re.S)[1];definition=re.search(r'<p class="definition">(.*?)</p>',s,re.S)[1]
  note=re.search(r'<div class="note">(.*?)</div>',s,re.S);research=re.search(r'<section class="section" aria-labelledby="examples">(.*?)</section>',s,re.S)
  body=research[1] if research else '';n=body.count('class="example"')
  body=body.replace('<h2 id="examples">한국어 예문</h2>','<h2 id="research-examples">이전 연구의 한국어 예문</h2>')
  files=re.findall(r'(?:src|href)="diagrams/([^"/]+\.svg)"',body);diagrams.update(files);body=body.replace('diagrams/','assets/research/')
  data.append({'label':tag,'name':korean,'english':clean(english),'file':p.name,'previous_definition':clean(definition),'previous_note_html':note[1] if note else '', 'research_html':body,'research_examples':n,'previous_url':'https://jungyeul.github.io/k-ud-deprel/'+p.name})
 assert len(data)==66
 for name in diagrams:shutil.copy2(source/'diagrams'/name,ROOT/'assets/research'/name)
 for p in (source/'LICENSES').iterdir():
  if p.is_file():shutil.copy2(p,ROOT/'LICENSES'/p.name)
 shutil.copy2(source/'style.css',ROOT/'resources/previous-style.css')
 index=(source/'index.html').read_text();sources=re.search(r'<section[^>]*id="sources"[^>]*>(.*?)</section>',index,re.S)[1]
 (ROOT/'resources/previous-guidelines.json').write_text(json.dumps({'title':'다시 쓰는 한국어 UD 주석 지침','relations':data,'source_list_html':sources,'research_examples':sum(x['research_examples'] for x in data),'research_diagrams':len(diagrams)},ensure_ascii=False,indent=2)+'\n')
 shutil.copy2(source/'examples.txt',ROOT/'research-examples.txt')
 print(json.dumps({'previous_relations':len(data),'research_examples':sum(x['research_examples'] for x in data),'preserved_diagrams':len(diagrams)},ensure_ascii=False))

PREFERRED={'obj':[('302001.fid.utf8-s00027',3)],'ccomp': [('302002.fid.utf8-s00014', 10), ('303002.fid.utf8-s00031', 5), ('306006.fid.utf8-s00005', 21)],
 'xcomp': [('307000.fid.utf8-s00013', 27), ('302002.fid.utf8-s00029', 10)],
 'conj': [('302005.fid.utf8-s00004', 1), ('306003.fid.utf8-s00020', 5)],
 'punct': [('302005.fid.utf8-s00004', 4), ('303002.fid.utf8-s00031', 7), ('302002.fid.utf8-s00014', 5)],
 'nmod': [('303006.fid.utf8-s00030', 17), ('308009.fid.utf8-s00019', 1), ('306000.fid.utf8-s00038', 13)],
 'flat': [('310011.fid.utf8-s00002',2),('307010.fid.utf8-s00024', 1), ('316009.fid.utf8-s00001', 20)],
 'root': [('303002.fid.utf8-s00031', 6)],
 'det': [('316009.fid.utf8-s00001', 21), ('307010.fid.utf8-s00024', 3)],
 'fixed': [('309009.fid.utf8-s00030', 6)],
 'advcl': [('303001.fid.utf8-s00002', 7)],
 'acl:relcl': [('306010.fid.utf8-s00043', 3)],
 'case': [('310004.fid.utf8-s00001', 4), ('302002.fid.utf8-s00029', 8)],
 'amod': [('307009.fid.utf8-s00043', 5)],
 'compound': [('310002.fid.utf8-s00022', 3)],
 'orphan': [('320005.fid.utf8-s00040', 13)],
 'iobj': [('307008.fid.utf8-s00028', 2)],
 'obl:arg': [('320005.fid.utf8-s00015', 4), ('320008.fid.utf8-s00041', 15)],
 'nummod': [('303001.fid.utf8-s00022', 14)],
 'cop': [('303003.fid.utf8-s00003', 14)],
 'nsubj': [('303000.fid.utf8-s00051', 3),('320001.fid.utf8-s00018',13)],
 'appos': [('310011.fid.utf8-s00002',26),('316009.fid.utf8-s00001', 24), ('308004.fid.utf8-s00015', 15)]}
BUNDLES={('310011.fid.utf8-s00002',2):[1,2,3,4],('310011.fid.utf8-s00002',26):[24,25,26,27,28],('320001.fid.utf8-s00018',13):[10,13,17,21,23,25],('302001.fid.utf8-s00027',3):[3,4,7,8,9],('310004.fid.utf8-s00001', 4): [4, 6, 8],
 ('302002.fid.utf8-s00029', 10): [7, 8, 9, 10],
 ('303001.fid.utf8-s00022', 14): [14, 15, 18],
 ('303003.fid.utf8-s00003', 14): [14, 16],
 ('303000.fid.utf8-s00051', 3): [3, 5, 7, 9],
 ('308004.fid.utf8-s00015', 15): [11, 12, 13, 15, 16],
 ('320005.fid.utf8-s00040', 13): [11, 13],
 ('302002.fid.utf8-s00029', 8): [7, 8, 9, 10],
 ('306006.fid.utf8-s00005', 19): [19, 21],
 ('306000.fid.utf8-s00038', 13): [13, 35],
 ('302002.fid.utf8-s00014', 10): [5, 9, 10, 11, 12, 14],
 ('302002.fid.utf8-s00014', 5): [5, 9, 10, 11, 12, 14],
 ('303002.fid.utf8-s00031', 5): [4, 5, 6, 7],
 ('303002.fid.utf8-s00031', 6): [4, 5, 6, 7],
 ('303002.fid.utf8-s00031', 7): [4, 5, 6, 7],
 ('302005.fid.utf8-s00004', 1): [1, 2, 3, 4, 5],
 ('302005.fid.utf8-s00004', 4): [1, 2, 3, 4, 5],
 ('303006.fid.utf8-s00030', 17): [17, 19],
 ('307000.fid.utf8-s00013', 27): [27, 29],
 ('303000.fid.utf8-s00014', 6): [3, 5, 6],
 ('316001.fid.utf8-s00044', 27): [27, 28, 29],
 ('303003.fid.utf8-s00031', 4): [1, 4, 11],
 ('316009.fid.utf8-s00001', 20): [19, 20, 21, 22, 24, 28],
 ('316009.fid.utf8-s00001', 24): [19, 20, 21, 22, 24, 28],
 ('316009.fid.utf8-s00001', 21): [19, 20, 21, 22, 24, 28],
 ('306006.fid.utf8-s00005', 21): [19, 21]}
def portable(e):
 keep=['source_sent_id','sent_id','split','token_id','form','head','head_form','proposed_deprel','rule','group','reason','dictionary','dictionary_case_bindings','constituency','propbank','native_analysis','head_native_analysis','predicate_lookup_status']
 z={k:e[k] for k in keep if k in e}
 for typ in ['name_parenthetical_revision','coordination_star_revision','detached_function_revision','klue_policy_transfer_revision','separated_marker_revision','open_head_rejudgment','residual_rejudgment','quotation_rejudgment','auxiliary_rejudgment','recipient_rejudgment','auxiliary_policy_adoption']:
  if not e.get(typ):continue
  p=e[typ];z[typ]={k:p[k] for k in ['dictionary_frame_status','governing_dictionary','inner_dictionary','direct_head_dictionary','original_span','original_category','selected_frame_evidence','lookup_normalizations','kind'] if k in p}
  refs=[]
  for item in p.get('stdict_evidence',[]):
   refs.append({'query':item['query'],'status':item['status'],'references':[{k:r[k] for k in ['word_no','headword','url','pos','sense_example_id'] if k in r} for r in item.get('references',[])]})
  if refs:z[typ]['stdict_references']=refs
 return z

def penn(source):
 sentences={h['source_sent_id']:(h,r) for p in sorted((source/'data').glob('*.conllu')) for h,r in blocks(p)}
 counts=collections.Counter();best={};needed={k for xs in PREFERRED.values() for k in xs};wanted={};extra={}
 def score(e):
  h,rs=sentences[e['source_sent_id']];n=len(rs);return (n<5 or n>32,e.get('dataset_group')=='additional',not bool(e.get('dictionary')),n,len(h['text']),e['source_sent_id'],e['token_id'])
 for line in (source/'token-decisions.jsonl').open():
  e=json.loads(line);lab=e['proposed_deprel'];counts[lab]+=1;k=e['source_sent_id'],e['token_id']
  assert e['status']=='supported' and lab!='_'
  if k in needed:wanted[k]=e
  eligible=True and (lab!='nmod' or e['form'].endswith('의')) and (lab!='compound' or e['form']=='모금') and (lab!='xcomp' or e['rule']!='open_clause_audit')
  if eligible and (lab not in best or score(e)<score(best[lab])):best[lab]=e
  # Extra construction-specific examples use actual attested tokens only.
  if lab=='advcl' and e['form']=='위해' and ('purpose' not in extra or score(e)<score(extra['purpose'])):extra['purpose']=e
  if lab=='ccomp' and 'adopted' in e['rule'] and ('aux-spaced' not in extra or score(e)<score(extra['aux-spaced'])):extra['aux-spaced']=e
  if lab=='xcomp' and e['rule']!='open_clause_audit' and e['head_form'] not in {'라고','이라고'} and ('control' not in extra or score(e)<score(extra['control'])):extra['control']=e
  if e['source_sent_id']=='310007.fid.utf8-s00017' and e['form']=='아버지':extra['quoted-fragment']=e
  if e['form']=='신' and e.get('open_head_rejudgment'):extra['truncated-coordination']=e
 assert len(counts)==30 and sum(counts.values())==132041 and needed<=set(wanted)
 by_relation={};selected={}
 def include(e):
  k=e['source_sent_id'],e['token_id'];identifier=e['source_sent_id'].replace('.fid.utf8','')+'-t'+str(e['token_id']);selected[k]=e;return identifier
 for lab in sorted(counts):
  candidates=[wanted[k] for k in PREFERRED.get(lab,[])];assert all(e['proposed_deprel']==lab for e in candidates),(lab,[(e['form'],e['proposed_deprel']) for e in candidates])
  generic=best[lab]
  if (not candidates or lab in {'root','ccomp','fixed'}) and (generic['source_sent_id'],generic['token_id']) not in {(e['source_sent_id'],e['token_id']) for e in candidates}:candidates.append(generic)
  by_relation[lab]=[include(e) for e in candidates]
 for name,e in extra.items():
  identifier=include(e);lab=e['proposed_deprel']
  if identifier not in by_relation[lab]:by_relation[lab].append(identifier)
 examples=[]
 for (sid,i),e in selected.items():
  h,rs=sentences[sid];hd={int(r[0]):int(r[10]) for r in rs};assert sum(v==0 for v in hd.values())==1
  for j in hd:
   seen=set()
   while j:assert j not in seen;seen.add(j);j=hd[j]
  tokens=[{'id':int(r[0]),'form':r[1],'lemma':r[2],'upos':r[3],'xpos':r[4],'original_head':int(r[6]),'original_relation':r[7],'head':int(r[10]),'relation':r[11]} for r in rs]
  focus=BUNDLES.get((sid,i),[i]);assert all(1<=n<=len(rs) for n in focus)
  examples.append({'id':include(e),'source_sent_id':sid,'sent_id':h['sent_id'],'split':h['split'],'text':h['text'],'token_spans':json.loads(h['token_spans']) if 'token_spans' in h else None,'focus':focus,'primary':i,'relation':e['proposed_deprel'],'tokens':tokens,'evidence':portable(e),'extra_construction':[k for k,v in extra.items() if (v['source_sent_id'],v['token_id'])==(sid,i)]})
 out={'source_title':'Penn Korean Universal Dependency Treebank with adjudicated HEAD and DEPREL','source_url':'https://catalog.ldc.upenn.edu/LDC2023T05','counting_unit':'dependent token in the actual final 12-column corpus','files':112,'sentences':len(sentences),'tokens':sum(counts.values()),'relation_counts':dict(sorted(counts.items())),'by_relation':by_relation,'examples':sorted(examples,key=lambda e:e['id']),'extra_constructions':{k:include(e) for k,e in extra.items()},'original_columns':'7 HEAD and 8 DEPREL from the source Penn UD resource','current_columns':'11 adjudicated HEAD and 12 adjudicated DEPREL','full_corpus_included':False}
 (ROOT/'resources/penn-examples.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'Penn_relations':len(counts),'selected_examples':len(examples),'source_sentences':len({e['source_sent_id'] for e in examples}),'extra_constructions':out['extra_constructions']},ensure_ascii=False))
def dictionary_context(source):
 import sqlite3
 db=sqlite3.connect('file:'+str(source.resolve())+'?mode=ro',uri=True);out={}
 for lemma in ['오다','있다','싶다','설명하다','규정하다','권하다','시키다','위하다','보다','알려지다','이다','팔다','포함되다']:
  out[lemma]=[{'frame_id':f,'pattern':p,'semantic_class':s} for f,p,s in db.execute('select frame_id,pattern,sem_class from frames where lemma=?',(lemma,))]
 db.close();(ROOT/'resources/dictionary-context.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--previous',type=Path);p.add_argument('--penn',type=Path);p.add_argument('--dictionary',type=Path);a=p.parse_args()
 if a.previous:previous(a.previous)
 if a.penn:penn(a.penn)
 if a.dictionary:dictionary_context(a.dictionary)
