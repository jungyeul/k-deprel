#!/usr/bin/env python3
"""Extract selected current KLUE rows and their recorded lexical evidence read-only."""
import argparse,collections,json,sqlite3
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def blocks(path):
 h={};rows=[]
 for l in path.read_text().splitlines()+['']:
  if l.startswith('# ') and ' = ' in l:k,v=l[2:].split(' = ',1);h[k]=v
  elif l and not l.startswith('#'):rows.append(l.split('\t'))
  elif rows:yield h,rows;h={};rows=[]
def prepare(source,dictionary):
 specs=json.loads((ROOT/'resources/klue-example-selection.json').read_text())['examples'];wanted={s['sent_id'] for s in specs};sentences={};counts=collections.Counter();n=0
 for p in (source/'data').glob('*.conllu'):
  for h,rs in blocks(p):
   n+=1;counts.update(r[11] for r in rs)
   if h['sent_id'] in wanted:sentences[h['sent_id']]=(h,rs)
 assert len(sentences)==len(wanted) and counts['_']==0
 needed={(s['sent_id'],i) for s in specs for i in s['focus']};decisions={}
 for l in (source/'token-decisions.jsonl').open():
  e=json.loads(l)
  if (e['sent_id'],e['token_id']) in needed:decisions[e['sent_id'],e['token_id']]=e
 assert set(decisions)==needed
 db=sqlite3.connect('file:'+str(dictionary.resolve())+'?mode=ro',uri=True);supp=json.loads((source/'supplementary-dictionary-evidence.json').read_text());examples=[];by=collections.defaultdict(list)
 for s in specs:
  sid,i=s['sent_id'],s['token_id'];h,rs=sentences[sid];e=decisions[sid,i];assert e['status']=='supported' and (rs[i-1][11],e['deprel'])==(s['relation'],s['relation'])
  tokens=[dict(id=int(r[0]),form=r[1],lemma=r[2],upos=r[3],xpos=r[4],original_head=int(r[6]),original_relation=r[7],head=int(r[10]),relation=r[11]) for r in rs]
  for j in s['focus']:assert (decisions[sid,j]['head'],decisions[sid,j]['deprel'])==(tokens[j-1]['head'],tokens[j-1]['relation'])
  lookups=[]
  for j in s['focus']:
   for group in decisions[sid,j].get('dictionary',[]):lookups.extend(group.get('lookup_summary',[]))
   for key in ['adjudication','grammatical_copula_evidence']:
    a=decisions[sid,j].get(key,{})
    lookups.extend(a.get('dictionary_lookups',[]))
    if a.get('Sejong_frame_ids'):lookups.insert(0,{'lemma':'이다','sejong_status':'entry_with_frames','candidate_frame_ids':a['Sejong_frame_ids']})
  ds=[];seen=set()
  for d in lookups:
   lemma=d['lemma']
   if lemma in seen:continue
   seen.add(lemma);frames=[]
   for f in d.get('candidate_frame_ids',[]):
    row=db.execute('SELECT frame_id,pattern FROM frames WHERE frame_id=?',(f,)).fetchone()
    if row:frames.append({'frame_id':row[0],'pattern':row[1]})
   if lemma=='이다':frames=[f for f in frames if f['frame_id'].startswith('va:이다:')]
   ds.append({'lemma':lemma,'status':d.get('sejong_status'),'candidate_rolesets':d.get('candidate_rolesets',[]),'example_frames':frames[:4],'sense_status':'candidate_not_uniquely_assigned'})
  refs=[]
  if sid.endswith('03911_wikitree'):refs=[x for x in supp['sources'] if '469673' in x['url'] or '324942' in x['url']]
  if sid.endswith('04097_wikitree'):refs=[x for x in supp['sources'] if '313258' in x['url']]
  if sid.endswith('02474_wikitree') and i==7:refs=[x for x in supp['sources'] if '326260' in x['url']]
  identifier=sid+'-t'+str(i);by[s['relation']].append(identifier)
  prior_case=any(t['id'] in s['focus'] and t['relation']=='case' and t['upos']=='ADP' for t in tokens)
  examples.append({'guideline_correspondence':'prior_case_direction' if prior_case else 'current_selected_criterion','id':identifier,'corpus':'klue','source_sent_id':sid,'sent_id':sid,'split':h['split'],'text':h['text'],'focus':s['focus'],'primary':i,'relation':s['relation'],'title':s['title'],'tokens':tokens,'evidence':{'reason':s['reason'],'rule':e['rule'],'dictionary':ds,'stdict_statuses':e.get('stdict',[]),'verified_supplementary_sources':refs,'source_dependency_is_original':True,'constituency_witnesses':'dependency-derived silver, not independent gold','PropBank_status':'roleset candidates, not KLUE gold semantic roles'}})
 db.close();out={'corpus':'KLUE dependency parsing','source_url':'https://github.com/KLUE-benchmark/KLUE','source_sentences':n,'source_tokens':sum(counts.values()),'relation_counts':dict(counts),'examples':examples,'by_relation':dict(by),'full_corpus_included':False,'original_columns':'7 HEAD and 8 DEPREL in the token-aligned original KLUE layer','current_columns':'11 current HEAD and 12 current DEPREL','policy':'Read-only selected cases; no token, HEAD, DEPREL or dictionary changes.'}
 (ROOT/'resources/klue-examples.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'KLUE_examples':len(examples),'source_sentences':len(wanted),'relations':len(by),'corpus_modified':False}))
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--corpus',type=Path,required=True);p.add_argument('--dictionary',type=Path,required=True);a=p.parse_args();prepare(a.corpus,a.dictionary)
