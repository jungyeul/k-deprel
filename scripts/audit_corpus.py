#!/usr/bin/env python3
"""Describe current auxiliary-label correspondence without changing annotations."""
import argparse,collections,csv,json,sqlite3
from pathlib import Path
from prepare_examples import blocks,portable
ROOT=Path(__file__).resolve().parents[1]
def run(corpus,heads,dictionary,stdict,private_output=None):
 sentences={h['source_sent_id']:(h,rs) for p in (corpus/'data').glob('*.conllu') for h,rs in blocks(p)};counts=collections.Counter();records=[];candidates=[]
 for line in (heads/'sentence-evidence.jsonl').open():
  e=json.loads(line);h,rs=sentences[e['source_sent_id']]
  for i,j in e['auxiliary_groups']:
   r=rs[i-1];g=rs[j-1];assert int(r[10])==j
   rec={'source_sent_id':e['source_sent_id'],'sent_id':h['sent_id'],'split':h['split'],'token_id':i,'form':r[1],'head':j,'head_form':g[1],'relation':r[11],'head_lemma':g[2],'head_xpos':g[4],'text':h['text'],'status':'adopted_ccomp_criterion_applied' if r[11]=='ccomp' else 'existing_label_requires_criterion_correspondence_review'}
   counts[r[11]]+=1;records.append(rec)
   if r[11]=='xcomp' and '있' in g[2].split('+') and r[1].endswith('고'):candidates.append(rec)
 assert sum(counts.values())==4058 and counts=={'ccomp':2968,'xcomp':1090}
 candidates.sort(key=lambda e:(len(sentences[e['source_sent_id']][1]),len(e['text']),e['source_sent_id']))
 chosen=[]
 for e in candidates:
  if e['source_sent_id'] not in {x['source_sent_id'] for x in chosen}:chosen.append(e)
  if len(chosen)==2:break
 keys={(e['source_sent_id'],e['token_id']) for e in chosen};decisions={}
 for line in (corpus/'token-decisions.jsonl').open():
  e=json.loads(line);k=e['source_sent_id'],e['token_id']
  if k in keys:decisions[k]=e
 source=json.loads((ROOT/'resources/penn-examples.json').read_text());source['examples']=[e for e in source['examples'] if not any(x.startswith('legacy-auxiliary-') for x in e.get('extra_construction',[]))]
 for name in list(source['extra_constructions']):
  if name.startswith('legacy-auxiliary-'):del source['extra_constructions'][name]
 identifiers=[]
 for number,r in enumerate(chosen,1):
  sid,i=r['source_sent_id'],r['token_id'];h,rs=sentences[sid];e=decisions[sid,i];identifier=sid.replace('.fid.utf8','')+'-t'+str(i)
  tokens=[{'id':int(r[0]),'form':r[1],'lemma':r[2],'upos':r[3],'xpos':r[4],'original_head':int(r[6]),'original_relation':r[7],'head':int(r[10]),'relation':r[11]} for r in rs]
  item={'id':identifier,'source_sent_id':sid,'sent_id':h['sent_id'],'split':h['split'],'text':h['text'],'token_spans':json.loads(h['token_spans']),'focus':[i,r['head']],'primary':i,'relation':r['relation'],'tokens':tokens,'evidence':portable(e),'extra_construction':['legacy-auxiliary-'+str(number)],'usage':'correspondence_review_not_normative_xcomp_example'}
  source['examples'].append(item);source['extra_constructions']['legacy-auxiliary-'+str(number)]=identifier;identifiers.append(identifier)
 source['examples'].sort(key=lambda e:e['id']);(ROOT/'resources/penn-examples.json').write_text(json.dumps(source,ensure_ascii=False,indent=2)+'\n')
 db=sqlite3.connect('file:'+str(dictionary.resolve())+'?mode=ro',uri=True);frames=[{'frame_id':f,'pattern':p} for f,p in db.execute("select frame_id,pattern from frames where lemma='있다' and pattern like '%-고%aux%'")];db.close()
 std=json.loads(stdict.read_text());entries=std['terms']['있다'];assert entries['status']=='verified_entries'
 refs=[{'word_no':e['word_no'],'headword':e['headword_label'],'url':e['url']} for e in entries['entries']]
 report={'scope':'현재 source-confirmed auxiliary pairs and their actual recorded labels; no annotation changes','auxiliary_pairs':4058,'relations':dict(counts),'unassigned_in_this_set':0,'guideline':'Confirmed functional-head predicative complements use ccomp in the adopted extension. An existing xcomp is not by itself evidence for obligatory control.','adopted_ccomp_applied':2968,'existing_xcomp_correspondence_review':1090,'interpretation':'1090 is a criterion-correspondence audit set, not unassigned DEPREL and not 1090 independently confirmed annotation errors. Review dictionary, original Penn and existing roles before a new application.','review_examples':identifiers,'sejong_frame_evidence':frames,'stdict_references':refs,'HEAD_changed':False,'DEPREL_changed':False,'old_guideline_modified':False}
 (ROOT/'resources/corpus-correspondence.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
 if private_output:
  private_output.mkdir(parents=True,exist_ok=True)
  with (private_output/'auxiliary-label-correspondence.csv').open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
 print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for n in ['corpus','heads','dictionary','stdict']:p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--private-output',type=Path);a=p.parse_args();run(a.corpus,a.heads,a.dictionary,a.stdict,a.private_output)
