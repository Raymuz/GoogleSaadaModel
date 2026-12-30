from pathlib import Path
import ast,re
BASE='T206R1_QUICK_BASKET'
RELEASE='T207_MATCH_AVAILABILITY'
JS='ui/gs_t165_predict_matches_ui.js'
HTML='ui/index.html'
ROUTER='gs_t165_predict_matches_router.py'
RT='gs_t189_runtime.py'
SPARSE='gs_t192a_runtime.py'
POL='gs_t205_policy.py'
FILES=(HTML,JS,ROUTER,RT,SPARSE,POL)
def asset(n):return Path(__file__).with_name(n).read_text()
def once(s,a,b,tag):
 if s.count(a)!=1:raise RuntimeError('T207_SCOPE_'+tag)
 return s.replace(a,b,1)
def change_condition(src,fn,match,edit):
 functions=[n for n in ast.parse(src).body if isinstance(n,ast.FunctionDef) and n.name==fn]
 if len(functions)!=1:raise RuntimeError('T207_FUNCTION_'+fn.upper())
 tests=[ast.get_source_segment(src,n.test) for n in ast.walk(functions[0]) if isinstance(n,ast.If)]
 old=[x for x in tests if match(x)]
 if len(old)!=1:raise RuntimeError('T207_TEST_'+fn.upper())
 return once(src,old[0],edit(old[0]),fn.upper())
def runtime(s):
 s=once(s,"for q in rr if q.get('status')!='HOLD'"+'}',"for q in rr if q.get('status')!='HOLD' and not extra207(f,q)"+'}','ACCEPTED')
 name='upgrade_held'
 s=change_condition(s,name,lambda x:"not isinstance(rr,list)" in x and "not any" in x,
  lambda x:"not isinstance(rr,list) or not any(r.get('status') in ('HOLD','UNAVAILABLE') for r in rr)")
 s=change_condition(s,name,lambda x:x.replace(' ','')=="r.get('status')!='HOLD'",
  lambda x:"r.get('status')!='HOLD' and not extra207(f,r)")
 s=change_condition(s,name,lambda x:'IDENTITY_MAPPING_NOT_QUALIFIED' in x and 'any(' in x,
  lambda x:"BLOCK207.search(why) or (("+x+") and not extra207(f,r))")
 return once(s,'def upgrade_held(f,requested,result,route_fn,validate):',"""def upgrade_held(f,requested,result,route_fn,validate):
    from gs_t205_policy import extra207,BLOCK207,identity
    if not isinstance(result,dict) or identity(result.get('fixture') or {})!=identity(f):return result
    if any(r.get('fixture_key',f.get('fixture_key'))!=f.get('fixture_key') or BLOCK207.search(str(r.get('reason') or '')) for r in result.get('rows') or [] if r.get('status') in ('HOLD','UNAVAILABLE')):return result""",'RUNTIME')
def sparse(s):
 s=once(s,"for r in rr if r.get('status')!='HOLD'"+'}',"for r in rr if r.get('status')!='HOLD' and not extra207(f,r)"+'}','ACCEPTED')
 s=change_condition(s,'recover_basket',lambda x:'ELIGIBLE' in x and 'why' in x and 'HOLD' in x,
  lambda x:"not BLOCK207.search(why) and (("+x+") or extra207(f,r))")
 return once(s,'def recover_basket(f,prior,route_fn,validate):',"""def recover_basket(f,prior,route_fn,validate):
    from gs_t205_policy import extra207,BLOCK207,identity
    if identity(prior.get('fixture') or {})!=identity(f) or BLOCK207.search(str((prior.get('t189') or {}).get('reason',''))):return prior
    if any(r.get('fixture_key',f.get('fixture_key'))!=f.get('fixture_key') or BLOCK207.search(str(r.get('reason') or '')) for r in prior.get('rows') or [] if r.get('status') in ('HOLD','UNAVAILABLE')):return prior""",'SPARSE')
def policy(s):
 i=s.index('        reasons=[',s.index('def attach('));j=s.index('    except Exception:return result',i)
 s=s[:i]+asset('replace.txt')+s[j:]
 s=once(s,"if not rr or any(r.get('fixture_key',key)!=key", """if any(r.get('fixture_key',key)!=key for r in rr):return unavailable('No verified prediction was returned for this selection.')
        # Unlabelled supplemental outputs do not resolve or block genuine core history gaps.
        rr=[r for r in rr if r.get('status')!='SUPPLEMENTARY_RAW_LABEL']
        if not rr or any(r.get('fixture_key',key)!=key""",'POLICY')
 s=once(s,"        if any(standard(row,key) for row in rr):","""        if any(standard(row,key) for row in rr):
            reasons207=[str((result.get(k) or {}).get('reason','')) for k in ('t189','t192a')]
            partial207=[] if any(BLOCK207.search(w) for w in reasons207) else details207(f,rr,routes,loader,clock)""",'PARTIAL')
 s=once(s,"dict(state='STANDARD',heading=","dict(state='STANDARD',lines207=partial207,heading=",'LINES')
 return s+'\n'+asset('gaps.txt')
def router(s):
 s=once(s,BASE,RELEASE,'RELEASE')
 s=once(s,' def market(x):return re.sub',""" def market(x):
  raw=str(x or '').strip().lower()
  names={'worldwide/match_result':'result3','worldwide/btts':'btts','worldwide/over_2_5':'total_over_2_5'}
  if raw in names:return names[raw]
  if raw.startswith(('v9_original/','worldwide/')):return ''
  return re.sub""",'PUBLIC')
 s=once(s,"   else:ans['availability_t205'].pop('summary',None)", """   else:
    info=ans['availability_t205'];info.pop('summary',None)
    if av.get('state')=='DATA_UNAVAILABLE':
     info['notice']={
      'An integrity or identity check needs attention.':'We could not confirm the teams or results for this match.',
      'No compatible result for the selected market.':'This selection is unavailable. Try a different market.',
      'Recent results could not be verified for this exact fixture.':'We could not verify recent results for these teams.',
      'No matching recent completed games were available.':'There are too few verified results for these teams.'
     }.get(av.get('summary'),'There is no reliable prediction for this selection.')
     if av.get('context207'):info['notice']=av['context207']""",'NOTICE')
 s=once(s,"   if av.get('state')=='LIMITED_HISTORY':","""   if av.get('lines207'):
    ans['availability_t205']['lines207']=[take(x,'market hits games one_side') for x in av['lines207']]
   if av.get('state')=='LIMITED_HISTORY':""",'LINES_PUBLIC')
 return s
def javascript(s):
 s=once(s," s=s.replace(/^worldwide",r""" s=s.replace(/^\/+\s*/,'').replace(/^worldwide""",'SLASH')
 s=once(s," if(k==='yes'||k==='no')", """ if(/^O [0-9]/.test(label)&&['under or equal','under or equal to','under or equals'].includes(k))return 'No';
 if(k==='yes'||k==='no')""",'OUTCOME')
 s=once(s,' const p=d.availability_t205;',""" const p=d.availability_t205;
 if(!Array.isArray(d.rows)||!sameFixture(d.fixture,f)||['event_id','home_provider_id','away_provider_id','provider','league_code'].some(k=>!f[k]||String(d.fixture[k])!==String(f[k]))||!Number.isFinite(Date.parse(f.kickoff_utc))||Date.parse(f.kickoff_utc)!==Date.parse(d.fixture.kickoff_utc))throw Error('Refresh this match.');""",'IDENTITY')
 s=once(s,"  if(p?.state==='LIMITED_HISTORY'){", """  if(first.failure207){
   section.append(mk('p',first.changed207?'This match could not be confirmed. Refresh the schedule.':'We could not load this match. Your other predictions are saved on this page.'));
   if(!first.changed207)section.append(button('Retry this match',()=>retry207(first)));
   host.append(section);continue
  }
  if(p?.state==='LIMITED_HISTORY'){""",'ERROR_CARD')
 s=once(s,"'No prediction is available for this selection yet.'","p?.notice||'There is no reliable prediction for this selection.'",'NOTICE_JS')
 s=once(s,"if(missing.length){","if(missing.length&&data.length){",'MISSING')
 s=once(s,"'Limited history · '+p.summary","'Match outlook · '+p.summary",'MATCH_OUTLOOK')
 s=once(s,"mk('small',p.note)","mk('small','Recent form only. This is not a prediction for individual markets. '+(p.note||''))",'OUTLOOK_NOTE')
 s=once(s,"async function predictFixture(f,markets){const d=await get('/predict',{sport:f.sport,date:f.date_local,event_id:f.event_id,markets:markets.join(',')});return responseRows205(d,f)}",asset('retry.js'),'PREDICT')
 s=once(s,"catch(e){failed++;rows=ms.map(m=>({fixture:fname(f),market:m,status:'HOLD',reason:'Prediction temporarily unavailable.'}));}","catch(e){failed++;rows=[failure207(f,ms,e)]}",'FAILED')
 s=once(s,"+' fixtures; '+S.rows.length+' markets checked.'","+' fixtures.'",'PROGRESS')
 s=once(s,"if(current())status(items.length+' '+(items.length===1?'match':'matches')+' checked.'+(failed?' Some requests could not be completed.':'')","if(current())status(summary207(items.length,failed)",'SUMMARY')
 s=once(s,'  if(missing.length&&data.length){',asset('lines.js')+"  const absent=missing.filter(m=>!estimates.some(v=>v.market===m));\n  if(absent.length&&data.length){",'LINES_JS')
 s=once(s,"missing.length+' unavailable '+(missing.length===1","absent.length+' unavailable '+(absent.length===1",'COUNT')
 s=once(s,"missing.join(' · ')","absent.join(' · ')",'ABSENT')
 s=once(s,'if(info)appendSoccer206(section,info);','if(info&&!estimates.length)appendSoccer206(section,info);','OLD')
 return s
def apply(tree):
 changed={}
 for n,fn in [(HTML,lambda s:once(s,'/static/gs_t165_predict_matches_ui.js?v=T206R1','/static/gs_t165_predict_matches_ui.js?v=T207','HTML')),(JS,javascript),(ROUTER,router),(RT,runtime),(SPARSE,sparse),(POL,policy)]:
  v=fn(tree[n].decode())
  if n.endswith('.py'):compile(v,n,'exec')
  changed[n]=v.encode()
 return changed
