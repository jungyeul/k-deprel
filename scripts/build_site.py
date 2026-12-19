#!/usr/bin/env python3
"""Build a static Korean dependency guideline from cited and Penn examples."""
from __future__ import annotations
import html,json,re,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
TITLE='다시 다시 쓰는 한국어 UD 주석 지침'
REPO='https://github.com/jungyeul/k-deprel'
def esc(x):return html.escape(str(x),quote=True)
def slug(x):return x.replace(':','-')
def load(name):return json.loads((ROOT/'resources'/name).read_text())
PREV=load('previous-guidelines.json');RULES=load('annotation-rules.json');PENN=load('penn-examples.json');AUDIT=load('corpus-correspondence.json')
CAT={r['label']:r for r in PREV['relations']};EX={e['id']:e for e in PENN['examples']}
ALIASES={'aux':['303002-s00031-t5',PENN['extra_constructions'].get('aux-spaced')],'aux:pass':[],
 'mark':['302002-s00014-t10','307000-s00013-t27','303006-s00030-t17']}
def page(name,title,content,wide=False):
 h='''<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>'''+esc(title+' | '+TITLE if title!=TITLE else TITLE)+'''</title><link rel="stylesheet" href="style.css"></head><body><a class="skip" href="#main">본문으로 건너뛰기</a><header class="mast"><nav class="shell" aria-label="주 메뉴"><a class="brand" href="index.html">'''+TITLE+'''</a><div class="nav-links"><a href="index.html#relations">관계 색인</a><a href="principles.html">주석 원칙</a><a href="comparison.html">이전 지침과의 비교</a><a href="data-audit.html">자료 대응</a><a href="sources.html">자료와 출처</a></div></nav></header><main id="main" class="'''+('shell' if wide else 'reading')+'">'+content+'''</main><footer><div class="shell">화살표는 핵 → 의존소입니다. 연구 예문은 원래 분석을 보존하고 Penn 예문은 현재 HEAD·DEPREL을 표시합니다. <a href="https://jungyeul.github.io/k-ud-deprel/">이전 지침</a> · <a href="'''+REPO+'''">GitHub 저장소</a> · <a href="https://universaldependencies.org/u/dep/index.html">Universal Dependencies</a></div></footer></body></html>'''
 (ROOT/name).write_text(h+'\n')
def paragraphs(xs):return ''.join('<p>'+esc(x)+'</p>' for x in xs)
def section(title,body,ident=None):return '<section class="section"'+(' id="'+ident+'"' if ident else '')+'><h2>'+esc(title)+'</h2>'+body+'</section>'
def tag(x):return '<a class="tag" href="'+slug(x)+'.html"><code>'+esc(x)+'</code></a>'
def statement(label):
 x=RULES['relations'].get(label,{});return x.get('definition',CAT[label]['previous_definition'])
def penn_ids(label):return [i for i in ALIASES.get(label,PENN['by_relation'].get(label,[])) if i and i in EX]

def graph(example,original=False):
 """Draw only selected, source-verified edges; cropped tokens keep original IDs."""
 focus=example['focus'];ts={t['id']:t for t in example['tokens']};edges=[];endpoints=set(focus)
 for i in focus:
  t=ts[i];h=t['original_head'] if original else t['head'];rel=t['original_relation'] if original else t['relation'];edges.append({'dependent':i,'head':h,'relation':rel});endpoints.add(h)
 positive=[j for j in endpoints if j];lo=min(positive);hi=max(positive);visible=list(range(lo,hi+1));nodes=([0] if 0 in endpoints else [])+visible
 forms={0:'ROOT',**{i:t['form'] for i,t in ts.items()}}
 widths={i:max(57,18*len(forms[i])+20) for i in nodes};cx={};cursor=22
 for i in nodes:cx[i]=cursor+widths[i]/2;cursor+=widths[i]+22
 intervals=[]
 for edge in sorted(edges,key=lambda e:(abs(e['dependent']-e['head']),e['dependent'])):
  a,b=sorted([cx[edge['head']],cx[edge['dependent']]]);level=0
  while any(l==level and not(b+12<aa or a-12>bb) for aa,bb,l in intervals):level+=1
  intervals.append((a,b,level));edge['level']=level
 height=124+32*max((e['level'] for e in edges),default=0);base=height-50;width=max(240,math.ceil(cursor));ident=example['id']+('-original' if original else '-current')
 desc='; '.join(e['relation']+': '+forms[e['head']]+'_'+str(e['head'])+' → '+forms[e['dependent']]+'_'+str(e['dependent']) for e in edges)
 out=['<svg xmlns="http://www.w3.org/2000/svg" width="'+str(width)+'" height="'+str(height)+'" viewBox="0 0 '+str(width)+' '+str(height)+'" role="img" aria-labelledby="title desc" data-example="'+ident+'">', '<title id="title">'+esc(example['text'])+'</title><desc id="desc">'+esc(desc)+'</desc>', '<metadata>'+esc(json.dumps({'source_sent_id':example['source_sent_id'],'displayed_token_range':[lo,hi],'edges':[{k:e[k] for k in ['dependent','head','relation']} for e in edges]},ensure_ascii=False))+'</metadata>', '<defs><marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 1 1 L 9 5 L 1 9" fill="none" stroke="#3f465d" stroke-width="1.3"/></marker></defs>', '<rect width="100%" height="100%" fill="#fff"/><style>text{font-family:"Apple SD Gothic Neo","Noto Sans KR","Malgun Gothic",Arial,sans-serif}.edge path{fill:none;stroke:#3f465d;stroke-width:1.15}.word{font-size:17px;fill:#22273a}.number{font-size:11px;fill:#697183}.rel{font-family:ui-monospace,Menlo,monospace;font-size:12px;fill:#303574}</style>']
 for e in edges:
  x1=cx[e['head']];x2=cx[e['dependent']];rise=40+32*e['level'];top=base-rise;mid=(x1+x2)/2;label=e['relation'];box=7.6*len(label)+12
  out.append('<g class="edge" data-dependent="'+str(e['dependent'])+'" data-head="'+str(e['head'])+'" data-relation="'+esc(label)+'"><path marker-end="url(#arrow)" d="M '+str(x1)+' '+str(base-10)+' C '+str(x1)+' '+str(top)+' '+str(x2)+' '+str(top)+' '+str(x2)+' '+str(base-10)+'"/><rect x="'+str(mid-box/2)+'" y="'+str(base-rise*.75-11)+'" width="'+str(box)+'" height="19" rx="3" fill="white"/><text class="rel" x="'+str(mid)+'" y="'+str(base-rise*.75+2)+'" text-anchor="middle">'+esc(label)+'</text></g>')
 for i in nodes:
  out.append('<text class="word" x="'+str(cx[i])+'" y="'+str(base+12)+'" text-anchor="middle">'+esc(forms[i])+'</text><text class="number" x="'+str(cx[i])+'" y="'+str(base+30)+'" text-anchor="middle">'+str(i)+'</text>')
 out.append('</svg>');path=ROOT/'assets/penn'/(ident+'.svg');path.write_text(''.join(out)+'\n')
 return 'assets/penn/'+path.name,edges,[lo,hi]

def edge_text(e,original=False):
 ts={t['id']:t for t in e['tokens']};out='<ul class="edges" aria-label="핵에서 의존소로">'
 for i in e['focus']:
  t=ts[i];h=t['original_head'] if original else t['head'];rel=t['original_relation'] if original else t['relation'];out+='<li class="edge"><code>'+esc(rel)+'</code><span>'+esc((ts[h]['form'] if h else 'ROOT')+'_'+str(h))+'</span><span class="arrow">→</span><span>'+esc(t['form']+'_'+str(i))+'</span></li>'
 return out+'</ul>'
def illustration(e,original=False):
 path,edges,span=graph(e,original);caption=('원래 Penn UD 주석 · 7·8열' if original else '현재 Penn 분석 · 11·12열')
 crop=' · 발췌 토큰 '+str(span[0])+'–'+str(span[1]) if span!=[1,len(e['tokens'])] else ''
 natural_width=int(re.search(r'<svg[^>]+width="(\d+)"',(ROOT/path).read_text())[1]);compact=' compact-diagram' if natural_width<=760 else ''
 return '<figure class="dependency-figure current-figure" tabindex="0"><div class="diagram-scroll"><img class="dependency-diagram penn-diagram'+compact+'" src="'+path+'" alt="'+esc(caption)+'" loading="lazy"></div><figcaption>'+caption+crop+' · <a href="'+path+'" download>SVG 저장</a></figcaption></figure>'
def current_table(e):
 ts={t['id']:t for t in e['tokens']};body='<div class="table-frame"><table class="arc-table"><thead><tr><th>토큰</th><th>원래 HEAD·관계</th><th>현재 HEAD·관계</th></tr></thead><tbody>'
 for i in e['focus']:
  t=ts[i];vals=[]
  for field,label in [('original_head','original_relation'),('head','relation')]:
   h=t[field];vals.append(esc((ts[h]['form'] if h else 'ROOT')+'_'+str(h))+'<br><code>'+esc(t[label])+'</code>')
  body+='<tr><th>'+esc(t['form']+'_'+str(i))+'</th><td>'+vals[0]+'</td><td>'+vals[1]+'</td></tr>'
 return body+'</tbody></table></div>'
def evidence(e):
 ev=e['evidence'];out='<details class="evidence"><summary>사전 문형·원본 구구조·기존 의미역 근거</summary>'
 ds=[]
 for d in ev.get('dictionary',[]):
  if d not in ds:ds.append(d)
 if ds:
  out+='<p>아래는 해당 용례에서 조회한 가능한 문형입니다. 어의의 유일 확정과 관계표지의 판정은 구별합니다.</p><ul>'
  for d in ds[:3]:
   out+='<li>'+esc(d['lemma'])+' · '+esc({'entry_with_frames':'항목·문형 있음','entry_without_frames':'항목 있음·문형 미기재','predicate_absent':'입력 사전에 항목 없음'}.get(d.get('status'),d.get('status','')))
   fs=d.get('example_frames',[])
   selected=ev.get('separated_marker_revision',{}).get('selected_frame_evidence',[])
   if selected:fs=[f for f in selected if f['frame_id'].split(':')[1]==d['lemma']] or fs
   # Prefer attested constructional frames over an unrelated first lexical sense.
   pool=FRAME_CONTEXT.get(d['lemma'],[])
   if d['lemma'] in {'오다','있다','싶다'} and (e['relation']=='ccomp' or 'aux' in ev.get('rule','')):fs=[f for f in pool if 'aux' in f['pattern']] or fs
   if d['lemma']=='설명하다' and 'quote' in ev.get('rule',''):fs=[f for f in pool if '=S' in f['pattern']] or fs
   if fs:out+='<ul>'+''.join('<li><code>'+esc(f['frame_id'])+'</code> · '+esc(f['pattern'])+'</li>' for f in fs[:3])+'</ul>'
   out+='</li>'
  out+='</ul>'
 original=ev.get('constituency',{}).get('original_penn') or {}
 if original:out+='<p>Penn 원본 범위: '+esc(original.get('function_category') or original.get('branch') or original.get('branch_category') or '연결 원본 확인')+' · 토큰 '+esc(original.get('function_span') or original.get('span',[]))+'</p>'
 roles=ev.get('propbank',[])
 if roles:out+='<p>기존 PropBank: '+esc('; '.join(str(x.get('roleset',''))+' '+str(x.get('role',x.get('label',''))) for x in roles[:4]))+' · 역할 번호를 문법 관계로 자동 치환하지 않습니다.</p>'
 refs=[]
 for name,v in ev.items():
  if isinstance(v,dict):
   for q in v.get('stdict_references',[]):
    for r in q.get('references',[]):
     if r['word_no'] not in {x['word_no'] for x in refs}:refs.append(r)
 refs.sort(key=lambda r:r['word_no'] not in {421619,473314,421558,100481})
 if refs:out+='<p>실제 확인한 표준국어대사전 항목: '+', '.join('<a href="'+esc(r['url'])+'">'+esc(r['headword'])+'</a>' for r in refs[:5])+'. 동음이의 항목 조회와 해당 어의 확정은 구별합니다.</p>'
 if ev.get('reason'):out+='<p class="metadata">문장별 근거: '+esc(ev['reason'])+'</p>'
 return out+'</details>'

def article(identifier,original_details=True,compact=False):
 e=EX[identifier];primary=e['tokens'][e['primary']-1];h=primary['head'];hform=e['tokens'][h-1]['form'] if h else 'ROOT'
 out='<article class="penn-example"><h3>'+esc(hform+'_'+str(h)+' → '+primary['form']+'_'+str(primary['id']))+' <code>'+esc(primary['relation'])+'</code></h3><p class="sentence">'+esc(e['text'])+'</p><p class="metadata"><code>'+esc(e['source_sent_id'])+'</code> · '+esc(e['sent_id'])+' · '+esc(e['split'])+'</p>'
 # The stored surface offsets show touching rows, rather than a guessed space.
 spans=e.get('token_spans');touch=[]
 if spans:
  for i,t in enumerate(e['tokens'][:-1]):
   u=e['tokens'][i+1]
   if (t['id'] in e['focus'] or u['id'] in e['focus']) and t['upos']!='PUNCT' and u['upos']!='PUNCT' and spans[i][1]==spans[i+1][0]:touch.append(t['form']+'_'+str(t['id'])+' + '+u['form']+'_'+str(u['id']))
 if touch:out+='<p class="unit-note">원문에서 공백 없이 이어지는 행: '+esc(', '.join(touch))+'. 그림의 토큰 번호는 현재 자료의 행을 보존합니다.</p>'
 out+=illustration(e)+edge_text(e)
 if original_details and any(t['head']!=t['original_head'] or t['relation']!=t['original_relation'] for t in e['tokens'] if t['id'] in e['focus']):
  out+='<details class="original"><summary>같은 문장의 원래 Penn UD 주석과 비교</summary><p>이전 지침을 자동 적용한 가상 분석이 아니라, 원래 Penn 자료의 실제 HEAD·DEPREL입니다.</p>'+illustration(e,True)+current_table(e)+'</details>'
 if not compact:out+=evidence(e)
 return out+'</article>'

def research_first(label):
 r=CAT[label];s=r['research_html'];m=re.search(r'<li class="example">(.*?)</li>',s,re.S)
 # Nested edges contain li elements, so close at the end of metadata instead.
 if 'class="example"' in s:
  starts=[m.start() for m in re.finditer('<li class="example">',s)];ordinal={'aux':2,'flat':2,'nmod':1}.get(label,0);start=starts[min(ordinal,len(starts)-1)];tail=s[start:];end=tail.find('</li><li class="example">')
  if end<0:end=tail.find('</li></ul></div>')
  if end<0:raise ValueError(('research_example_boundary',label))
  return '<ul class="example-list">'+tail[:end+5]+'</ul>'
 return '<p>이전 지침에는 이 관계의 확정된 한국어 연구 예문이 없습니다.</p><div class="previous-note">'+r['previous_note_html']+'</div>'

def relation_page(label):
 r=CAT[label];rule=RULES['relations'].get(label,{});n=PENN['relation_counts'].get(label,0);ids=penn_ids(label)
 body='<a class="breadcrumb" href="index.html#relations">← 의존 관계 색인</a><h1 class="relation-title"><code>'+esc(label)+'</code><span>'+esc(r['name'])+'</span></h1><p class="english" lang="en">'+esc(r['english'])+'</p><p class="definition">'+esc(statement(label))+'</p>'
 if label in {'aux','ccomp','xcomp'}:body+='<div class="note"><h2>지침과 전체 자료의 대응</h2><p>확인된 보조용언 4,058쌍 중 ccomp 2,968쌍과 기존 xcomp 1,090쌍을 구별합니다. 미부착은 없지만 기존 xcomp가 새 기준의 필수 통제에 대응하는지는 별도 대조가 필요합니다. <a href="data-audit.html">집계·대표 예문과 해석 범위</a>를 함께 확인하세요.</p></div>'
 if rule.get('criteria'):body+=section('적용과 구별','<ul class="criteria">'+''.join('<li>'+esc(x)+'</li>' for x in rule['criteria'])+'</ul>')
 else:body+=section('적용 범위','<p>이 관계의 기본 구분은 이전 지침을 유지합니다. 먼저 현재 지침의 <a href="principles.html">공통 주석 원칙</a>과 상위 관계를 확인합니다. 아래 기존 연구의 분석과 현재 Penn에서의 출현 여부를 구별합니다.</p>')
 body+=section('이전 지침과의 관계','<p class="previous-definition"><strong>이전 정의</strong> '+esc(r['previous_definition'])+'</p>'+('<p>'+esc(rule['change'])+'</p><p><a href="comparison.html#'+slug(label)+'">구성과 예문의 비교 보기</a></p>' if rule.get('change') else '<p>핵심 관계 구분을 유지하며 새로운 공통 핵·토큰·범위 기준에 따라 적용합니다.</p>')+'<p class="metadata"><a href="'+r['previous_url']+'">이전 지침의 원문</a> · 연구별 출처와 차이는 아래에 보존합니다.</p>')
 info='<p>현재 Penn 전체 자료에서 실제 <code>'+esc(label)+'</code>가 기록된 토큰은 '+f'{n:,}'+'개입니다. 한 건은 이 관계를 갖는 의존소 한 행입니다.</p>'
 if ids:
  if not n:info+='<p>아래는 이 표지를 새 방향으로 붙인 가상 예문이 아니라, 해당 구성에 현재 채택한 다른 관계표지를 사용하는 실제 예문입니다.</p>'
  info+=''.join(article(i) for i in ids)
 else:info+='<p>현재 Penn 자료에는 이 표지의 예문이 없습니다. 한국어에서 이 관계가 불가능하다는 뜻은 아니며, 가상의 Penn 예문을 만들지 않았습니다.</p>'
 body+=section('현재 Penn 용례',info)
 if r['research_examples']:body+='<section class="section" aria-labelledby="research-examples"><p class="prior-label">이전 연구의 원래 분석을 보존한 인용 예문입니다. 현재 지침으로 다시 주석한 그림이 아닙니다.</p>'+r['research_html']+'</section>'
 else:body+=section('이전 연구의 한국어 예문','<p>이전 지침에 이 표지로 확정한 한국어 연구 예문은 없습니다.</p>')
 if r['previous_note_html']:body+=section('이전 연구의 적용 논의','<div class="previous-note">'+r['previous_note_html']+'</div>')
 related=rule.get('related',[])
 if not related and ':' in label:related=[label.split(':')[0]]
 if related:body+=section('함께 볼 관계','<p class="related">'+' · '.join(tag(x) for x in related)+'</p>')
 page(r['file'],label+' · '+r['name'],body)

DIFFERENCES=[
 ('case','일반 격조사와 명사 서술 보어 표지','case',['302002-s00029-t8','310004-s00001-t8']),
 ('aux','보조용언의 작용 범위와 복합체의 대표','aux',['303002-s00031-t5',PENN['extra_constructions'].get('aux-spaced')]),
 ('conj','대등접속과 마지막 접속항','conj',['302005-s00004-t1','306003-s00020-t5']),
 ('mark','분리 인용 표지와 내용절','mark',['302002-s00014-t10']),
 ('xcomp','명명·평가와 이차 서술','xcomp',['302002-s00029-t8','307000-s00013-t27']),
 ('nmod','이름·제목 수식의 중개','nmod',['303006-s00030-t17','306000-s00038-t13']),
 ('fixed','문법화된 기능 표현의 내부','fixed',['309009-s00030-t6']),
 ('flat','성명·호칭과 명칭의 대표','flat',['307010-s00024-t1','316009-s00001-t20']),
 ('iobj','수신자와 선택된 사격 논항','iobj',['307008-s00028-t2','320005-s00015-t4']),
 ('punct','종결·인용 범위와 열거 쉼표','punct',['303002-s00031-t7','302005-s00004-t4']),
 ('orphan','술어 생략과 명시 성분의 승격','orphan',['303003-s00031-t4'])]

def comparison():
 body='<div class="hero"><h1>이전 지침과의 비교</h1><p>핵 선택·관계표지·구문 범위가 어디에서 달라지고 어디에서 유지되는지 이전 연구와 현재 Penn 예문으로 설명합니다.</p></div>'
 body+='<p>연구 예문과 Penn 예문은 서로 다른 문장입니다. 같은 문장의 두 주석처럼 취급하지 않습니다. 각 Penn 예문의 접힌 비교에는 원래 Penn UD의 실제 7·8열을 함께 제시합니다. 그것은 이전 지침 원칙을 자동 적용한 설명용 비교안과도 구별됩니다.</p>'
 rows='<div class="table-frame"><table><thead><tr><th>구성</th><th>이전 정의·연구</th><th>현재 채택</th></tr></thead><tbody>'
 brief={
 'case':('명사 핵 → 분리 격조사, case','일반 격조사 유지; 서술 보어·명칭 표지는 중개'),
 'aux':('본용언 → 보조용언, aux','마지막 보조용언 → 하위 서술, ccomp'),
 'conj':('첫 접속항 핵이 기본; 일부 연구는 후행 핵','마지막 접속항 대표, 원본 내부 경로 보존'),
 'mark':('내용 술어 → 표지, mark','외부 지배소 → 표지 → 내용 핵'),
 'xcomp':('한국어의 적용·제외에 연구별 차이','필수 통제·확인된 명사 이차 서술 구별'),
 'nmod':('일반 명사 수식·이름 관계','이름 수식에서 분리 표지의 중개 경로 명시'),
 'fixed':('첫 요소 대표; 일부 양태 표현은 후보','확인된 기능 표현과 후행 대표의 내부 fixed'),
 'flat':('첫 요소를 편의상 대표로 선택','확인된 명칭·호칭의 대표와 내부 경로 보존'),
 'iobj':('수신자 iobj와 obl의 연구별 차이','수신자·목적어 지위·선택 사격을 분리'),
 'punct':('구문 범위에 따른 문장부호 부착','원칙 유지; 현재 핵과 뒤 접속항 범위를 명시'),
 'orphan':('생략과 핵 인상; 적용 여부에 연구별 차이','원칙 유지; 마지막 접속항과 잔여 성분 명시')}
 for ident,title,label,ids in DIFFERENCES:rows+='<tr><th><a href="#'+ident+'">'+esc(title)+'</a></th><td>'+esc(brief[ident][0])+'</td><td>'+esc(brief[ident][1])+'</td></tr>'
 body+=rows+'</tbody></table></div>'
 for ident,title,label,ids in DIFFERENCES:
  rule=RULES['relations'][label];body+='<section class="section contrast-section" id="'+ident+'"><h2>'+esc(title)+'</h2><p>'+esc(rule.get('change') or statement(label))+'</p>'+paragraphs(rule['criteria'][:3])
  body+='<div class="comparison-grid"><div class="comparison-panel"><h3>이전 연구의 예문</h3><p class="metadata">원래 관계·출처를 보존합니다.</p>'+research_first(label)+'</div><div class="comparison-panel"><h3>현재 Penn의 예문</h3>'+''.join(article(i,compact=True) for i in ids[:1] if i and i in EX)+'</div></div>'
  if len(ids)>1:body+='<details class="more-examples"><summary>현재 기준의 추가 용례</summary>'+''.join(article(i) for i in ids[1:] if i and i in EX)+'</details>'
  body+='<p>관계별 전체 기준과 근거: '+tag(label)+(' · '+tag('ccomp') if label=='aux' else '')+'</p></section>'
 # Relation pages with localized changes link here as well.
 for label in ['ccomp','aux:pass','obl:arg','root','cc']:
  body+=section(CAT[label]['name']+'의 연결 기준','<p>'+esc(RULES['relations'][label].get('change') or statement(label))+'</p><p>'+tag(label)+'</p>',slug(label))
 body+=section('보편 UD와의 관계','<p>내용어 핵과 기능어 종속을 기본으로 하는 <a href="https://universaldependencies.org/u/overview/syntax.html">UD의 일반 원칙</a>을 참조합니다. 본 지침은 관계 목록을 사용하면서 확인된 한국어 보조·인용·접속의 핵 관례를 명시적으로 재정의합니다. 이러한 구성을 보편 UD와 동일한 HEAD 주석이라고 설명하지 않습니다.</p>')
 page('comparison.html','이전 지침과의 비교',body,True)

def principles():
 body='<div class="hero"><h1>한국어 의존 주석의 원칙</h1><p>'+esc(RULES['intro'])+'</p></div>'
 for i,item in enumerate(RULES['principles'],1):body+=section(item['title'],paragraphs(item['paragraphs']),'principle-'+str(i))
 body+=section('UD의 정의와 본 지침의 선택','<p><a href="https://universaldependencies.org/u/overview/syntax.html">UD 일반 원칙</a>은 기능어보다 내용어의 직접 관계를 우선합니다. <a href="https://universaldependencies.org/u/dep/ccomp.html">ccomp의 보편 정의</a>와 <a href="https://universaldependencies.org/u/dep/orphan.html">orphan의 생략 처리</a>를 참조하면서 본 지침의 기능핵 내부 확장과 접속 대표 관례를 구별합니다. 개별 차이와 실제 연구·Penn 예문은 <a href="comparison.html">비교 문서</a>에서 확인할 수 있습니다.</p>')
 page('principles.html','한국어 의존 주석의 원칙',body)

def index():
 old=sum(r['research_examples']>0 for r in CAT.values());body='<div class="hero"><h1>'+TITLE+'</h1><p>'+esc(RULES['intro'])+'</p></div><div class="intro-links"><a href="principles.html">공통 주석 원칙</a><a href="comparison.html">이전 지침과의 차이</a><a href="sources.html">자료·출처와 읽는 법</a></div>'
 body+='<div class="note"><h2>지침과 적용 자료를 구별합니다</h2><p>현재 Penn은 모든 행에 관계표지가 있지만, 전체 보조용언 연결 중 기존 xcomp 1,090쌍은 채택한 기능핵 ccomp 기준과의 대응을 확인해야 합니다. <a href="data-audit.html">자료 대응 점검</a>에 실제 건수와 예문을 기록했습니다.</p></div>'
 body+=section('관계를 고르기 전에','<p>표면 토큰, 술어의 선택 영역, 구성 전체의 대표 핵, 논항·수식·접속의 범위를 함께 확인합니다. 사전 문형과 원본 구구조, 기존 의미역을 대조하며 같은 조사·어미만으로 관계를 확정하지 않습니다.</p><p>기본 관계 37개와 하위 표지 29개를 유지합니다. 이전 연구 예문은 '+str(PREV['research_examples'])+'개이며 관계 페이지별 제시 횟수입니다. 현재 Penn의 '+str(len(PENN['relation_counts']))+'개 관계에서 실제 용례를 선정했습니다. 자료에서의 미출현을 한국어의 불가능으로 해석하지 않습니다.</p>')
 groups=[('핵심 논항',['nsubj','csubj','obj','iobj','ccomp','xcomp']),('비핵심 성분·수식',['obl','advcl','advmod','vocative','expl','dislocated','discourse']),('명사류의 내부',['nmod','appos','nummod','acl','amod','det','clf','case']),('기능어·보조 구성',['aux','cop','mark','fixed']),('접속·명칭·특수 관계',['conj','cc','flat','compound','orphan','parataxis','list','goeswith','reparandum','punct','root','dep'])]
 body+='<section class="section" id="relations"><h2>의존 관계 색인</h2><div class="taxonomy">'
 for heading,labs in groups:body+='<div><h3>'+heading+'</h3><p>'+' '.join(tag(l) for l in labs)+'</p></div>'
 body+='</div><p class="legend"><span class="dot"></span>이전 연구 예문 있음 ('+str(old)+'/66) · <span class="dot penn-dot"></span>현재 Penn에서 해당 표지 사용 (30/66)</p><ul class="relation-list">'
 for label,r in CAT.items():
  n=PENN['relation_counts'].get(label,0);body+='<li><a href="'+r['file']+'"><code class="tag">'+esc(label)+'</code><span class="label">'+('<span class="dot" title="이전 연구 예문"></span>' if r['research_examples'] else '')+('<span class="dot penn-dot" title="현재 Penn 사용"></span>' if n else '')+esc(r['name'])+'</span></a></li>'
 body+='</ul></section>'
 body+=section('중점 비교','<div class="topic-links">'+''.join('<a href="comparison.html#'+ident+'">'+esc(title)+'</a>' for ident,title,label,ids in DIFFERENCES)+'</div>')
 body+=section('예문의 두 층','<p>이전 연구의 문장·관계·출처는 인용 자료로 보존합니다. 새 Penn 예문은 확정한 현재 HEAD·DEPREL과 원본 문장 ID를 보여 줍니다. 동일 문장의 원래 Penn UD 주석을 함께 볼 때에도 이를 이전 지침 자체의 정답 자료와 구별합니다.</p><p>전체 코퍼스를 배포하는 사이트가 아니라 주석 기준과 선별 용례를 제공하는 지침입니다. <a href="sources.html">자료와 출처</a>에서 원자료와 재현 방법을 확인할 수 있습니다.</p>')
 page('index.html',TITLE,body,True)

def sources():
 body='<div class="hero"><h1>자료와 출처</h1><p>연구에서 제시된 관계, 현재 자료에 적용한 관계, 문형 후보를 구별해 기록합니다.</p></div>'
 body+=section('이전 연구의 한국어 예문','<p>이전 지침에 있는 '+str(PREV['research_examples'])+'개 연구 예문과 SVG를 보존했습니다. 관계 페이지별로 같은 문장이 다시 제시될 수 있으며 각 예문에는 원래 논문·면수·해당 관계를 남겼습니다. 출처에서 핵이 미표기된 예문에는 임의의 간선을 추가하지 않습니다.</p>'+PREV['source_list_html'].replace('examples.txt','research-examples.txt'))
 body+=section('현재 Penn 예문','<p><a href="https://catalog.ldc.upenn.edu/LDC2023T05">Penn Korean Universal Dependency Treebank (LDC2023T05)</a>에 연결된 확정 자료를 사용합니다. 원래 파일·문장 ID와 split을 보존하고 실제 11열 HEAD와 12열 DEPREL에서 선별 용례를 읽었습니다. 원래 Penn UD의 HEAD·DEPREL은 7·8열에 보존돼 있습니다.</p><p>용례의 근거 자료 전체는 112파일·5,010문장·132,041행이며 현재 30개 관계가 기록돼 있습니다. 지침에는 '+str(len(EX))+'개 설명 사례('+str(len({e['source_sent_id'] for e in EX.values()}))+'개 원본 문장)를 선별했습니다. 관계별 사용 수는 실제 의존소 행의 수이며 정확도 점수가 아닙니다.</p><p>선별 자료에는 문장·토큰·현재 관계·기존 관계·범위·가능 사전 문형·기존 의미역 근거를 기록했습니다. 전체 LDC 자료나 전체 사전은 이 저장소에 포함하지 않습니다. 원자료의 이용 조건은 해당 배포처를 따릅니다.</p>')
 body+=section('세종사전과 표준국어대사전','<p>입력 세종사전의 용언 항목·어의·문형·논항 정보와 실제로 확인한 <a href="https://stdict.korean.go.kr/">표준국어대사전</a>의 해당 항목을 참조합니다. 두 사전의 품사·문법 분류가 다르면 출처별 기술을 보존합니다. 예를 들어 입력 세종사전의 있다 보조 문형 Aaux와 표준국어대사전의 진행·결과 상태 보조동사 기술을 native 태그 변경의 근거로 자동 사용하지 않습니다.</p><p>사전 문형의 가능한 후보를 제시한 경우 어의가 하나로 확정됐다는 뜻은 아닙니다. 실제로 조회한 표준국어대사전의 항목 식별자와 URL이 있는 용례는 각 예문의 근거 펼침 항목에 연결했습니다. 확인되지 않은 항목을 확인한 것으로 표시하지 않습니다.</p>')
 body+=section('그림과 원자료의 대응','<p>이전 연구 SVG는 원래 페이지의 관계만 표시합니다. 현재 Penn SVG는 실제 토큰 번호와 필요한 간선을 보존하고, 긴 문장은 관련 토큰 범위를 발췌해 표시합니다. 주변에서 표시하지 않은 관계를 새로 추정하지 않습니다. 같은 문장의 이전 Penn UD 그림도 원래 7·8열만 사용합니다.</p><p>단일 루트·순환 부재와 관계 목록, 그림·표·예문 자료의 대응을 검사합니다. 이러한 대응 검사를 독립적인 주석 정확도 100%와 동일시하지 않습니다.</p>')
 body+=section('재현과 파일','<p>정적 HTML·CSS·SVG와 선별 JSON으로 구성됩니다. Python 표준 라이브러리로 페이지와 현재 Penn 그림을 재생성할 수 있습니다.</p><ul><li><a href="'+REPO+'/blob/main/README.md">README와 재현 명령</a></li><li><a href="resources/annotation-rules.json">현행 주석 원칙과 관계별 기준</a></li><li><a href="resources/previous-guidelines.json">이전 정의·연구 예문·출처</a></li><li><a href="resources/penn-examples.json">선별 Penn 용례와 실제 관계</a></li><li><a href="resources/dictionary-context.json">설명에 직접 관련되는 세종사전 문형</a></li><li><a href="research-examples.txt">이전 연구 예문 텍스트</a></li><li><a href="validation.json">페이지·예문·그림 대응 검사</a></li></ul>')
 body+=section('현재 기준과 자료의 대응','<p>모든 관계표지가 부착됐다는 사실과 전체 자료가 현재 기준을 완전히 반영한다는 주장은 구별합니다. <a href="data-audit.html">보조용언 전체 4,058쌍의 실제 표지 대조</a>에서 ccomp 2,968쌍과 기존 xcomp 1,090쌍을 확인했습니다. 1,090쌍은 미부착이 아니라 기준 대응 점검 집합이며, 이를 모두 오류로 확정한 것은 아닙니다.</p>')
 page('sources.html','자료와 출처',body)

def data_audit():
 body='<div class="hero"><h1>지침과 적용 자료의 대응</h1><p>관계표지가 부착된 상태와 채택한 분석 기준이 자료 전체에서 일관되게 실현된 상태를 구별합니다.</p></div>'
 body+=section('보조용언 전체의 실제 표지','<p>현재 HEAD가 마지막 보조용언을 핵으로 삼는 원본 확인 범위 4,058쌍을 실제 12열과 대조했습니다. 기능핵의 서술 보충부 ccomp 기준은 2,968쌍에 적용돼 있고, 1,090쌍에는 기존 xcomp가 남아 있습니다.</p><div class="table-frame"><table><thead><tr><th>상태</th><th>쌍 수</th></tr></thead><tbody><tr><th>채택한 ccomp 기준 적용</th><td>2,968</td></tr><tr><th>기존 xcomp와 현행 기준의 대응 점검</th><td>1,090</td></tr><tr><th>미부착</th><td>0</td></tr><tr><th>합계</th><td>4,058</td></tr></tbody></table></div>')
 body+=section('언어학적 판정의 범위','<p>세종사전의 있다 보조 문형은 선행 서술과의 구성 관계를 기술합니다. 주어가 생략되거나 선행 서술과 같은 주어로 해석된다는 사실만으로 xcomp의 필수 통제를 확정할 수 없습니다. 반대로 기존 xcomp가 기록됐다는 이유만으로 실제 통제 구문이라고 간주하지 않습니다.</p><ul>'+''.join('<li><code>'+esc(f['frame_id'])+'</code> · '+esc(f['pattern'])+'</li>' for f in AUDIT['sejong_frame_evidence'])+'</ul><p>아래 기존 xcomp 사례는 현행 규칙의 모범 예문으로 제시한 것이 아닙니다. 사전 어의·문형, 원본의 본용언·보조용언 범위, 기존 논항과 의미역을 대조할 자료 대응 점검 사례입니다. 1,090쌍 전체를 독립적으로 확인한 오류 건수로 해석하지 않습니다.</p>')
 body+=section('ccomp 기준이 적용된 실제 용례',article(PENN['extra_constructions']['aux-spaced']))
 body+=section('기존 xcomp의 대응 점검 용례',''.join(article(i) for i in AUDIT['review_examples']))
 body+=section('자료와 지침의 갱신 범위','<p>이 보조용언 대응 점검은 현재 자료의 HEAD·DEPREL·토큰·기존 의미역을 변경하지 않습니다. 보조용언의 정의와 ccomp 채택 기준은 본문에 기술하고 기존 xcomp 집합의 차이는 이 페이지에 공개합니다. 이후 자료를 고칠 때에는 사전과 원본에 따른 개별 판정과 변경 근거를 기록해야 합니다.</p><p><a href="resources/corpus-correspondence.json">집계·사전 항목과 예문 식별자</a> · '+tag('aux')+' · '+tag('ccomp')+' · '+tag('xcomp')+'</p>')
 page('data-audit.html','지침과 적용 자료의 대응',body)

FRAME_CONTEXT=load('dictionary-context.json') if (ROOT/'resources/dictionary-context.json').exists() else {}
if __name__=='__main__':
 (ROOT/'style.css').write_text((ROOT/'resources/previous-style.css').read_text()+(ROOT/'resources/style-additions.css').read_text())
 for r in CAT:relation_page(r)
 principles();comparison();index();sources();data_audit()
 print(json.dumps({'HTML_pages':71,'previous_relations':66,'preserved_research_examples':PREV['research_examples'],'Penn_examples':len(EX),'Penn_relation_types':len(PENN['relation_counts'])},ensure_ascii=False))
