from pathlib import Path
import re
JS='ui/gs_t165_predict_matches_ui.js'
HTML='ui/index.html'
ROUTER='gs_t165_predict_matches_router.py'
FILES=(JS,HTML,ROUTER)
def change(s,a,b):
 if s.count(a)!=1:raise RuntimeError('T208_SCOPE_'+a[:45])
 return s.replace(a,b,1)
def apply(old):
 s=old[JS].decode()
 h=old[HTML].decode()
 s=change(s,'function table(rows){',Path(__file__).with_name('winner.js').read_text()+'\nfunction table(rows){')
 s=change(s,'game206:f.fixture_key,teams206:[f.home_team,f.away_team]}));','game206:f.fixture_key,sport208:f.sport,teams206:[f.home_team,f.away_team]}));')
 s=change(s,'  for(const r of group){',"""  const f208={sport:first.sport208,home_team:first.teams206?.[0],away_team:first.teams206?.[1]};
  for(const r of group){""")
 s=change(s,'const item=outcome206(name,r.outcome),valid=',"const pick=selection208(f208,r.market,r.outcome),item=pick.item,valid=")
 s=change(s,'valid=r.verified===true&&item&&','valid=r.verified===true&&item&&item!=="Winner unavailable"&&')
 s=change(s,'const v=valid?{item,prob:',"const v=valid?{item,title208:pick.label,raw208:r.market,prob:")
 s=change(s,'const data=[...display].filter(([k,v])=>v),missing=',"""const seen208=new Set();
  const data=[...display].filter(([k,v])=>{if(!v||seen208.has(v.title208))return false;seen208.add(v.title208);return true}),missing=""")
 start=s.index('    const sides=first.teams206,three=')
 end=s.index('    if(three)title.append',start)
 s=s[:start]+"""    const three=name==='Match result'&&Object.keys(v.dist||{}).length===3;
    const tr=mk('tr'),out=mk('td',v.item);
    const other=new Map();
    for(const [key,n] of Object.entries(v.dist||{})){
     const opt=selection208(f208,v.raw208,key).item;
     if(Number.isFinite(n)&&n>=0&&n<=1&&opt&&opt!==v.item&&opt!=='Winner unavailable'&&!other.has(opt))other.set(opt,n)
    }
    if(other.size&&!['Yes','No','Winner unavailable'].includes(v.item)){
     const more=mk('details');more.open=!!info?.draw&&name==='Match result';more.append(mk('summary','Other outcomes'));
     for(const [opt,n] of other)more.append(mk('small',opt+' · '+(100*n).toFixed(1)+'%'));
     out.append(more)
    }
    const title=mk('td',v.title208);
"""+s[end:]
 s=change(s,"const lean=v.hits*2===v.games?'Even split':v.hits*2>v.games?'Lean yes':'Lean no';","""const selected=selection208(f208,v.market,v.hits*2>v.games?'Yes':'No');
    const lean=v.hits*2===v.games?'Even split':selected.item==='Winner unavailable'?'Recent results':('Lean '+selected.item);""")
 h=change(h,'/static/gs_t165_predict_matches_ui.js?v=T207','/static/gs_t165_predict_matches_ui.js?v=T208')
 h=change(h,"window.gs206Label(p.market_label||p.market)||window.gs206Label(p.market)","window.gs208Choice(f,p.market,p.outcome,p.market_label).label")
 h=change(h,"window.gs206Outcome(p.market,p.outcome)","window.gs208Choice(f,p.market,p.outcome,p.market_label).item")
 h=change(h,'outcomeOptions(x.market).map(o=>','window.gs208Options(x,outcomeOptions(x.market)).map(o=>')
 h=change(h,"window.gs206Outcome(x.market,o)||o","window.gs208Choice(x.fixture,x.market,o).item||o")
 if "esc(x.prediction.outcome)" in h:h=change(h,"esc(x.prediction.outcome)","esc(window.gs208Choice(x.fixture,x.market,x.prediction.outcome).item)")
 h=change(h,'content:data.reply,error:isError','content:window.gs208Agent(data),error:isError')
 s=change(s,'async function search(auto=false)',Path(__file__).with_name('schedule.js').read_text()+'\nasync function search(auto=false)')
 s=change(s,' p.replaceChildren(mk(\'strong\',\'Select scheduled fixtures\'));',""" const input208=id('matchQuery');
 if(input208)input208.placeholder=examples208[sport()]+'\\nOr ask for games on the selected date';
 p.replaceChildren(mk('strong','Select scheduled fixtures'));""")
 s=change(s,'const arr=d.fixtures||[];S.roster=',"if(day()!==date||sport()!==sp)return false;const arr=valid208(d,sp,date);S.roster=")
 s=change(s,' status((S.roster.length?',""" if(!S.roster.length){recovery208(sp,date,q,gen,ps,d,arr);return false}
 status((S.roster.length?""")
 s=change(s,"}catch(e){status('Search temporarily unavailable: '+e.message);return false}}","}catch(e){if(active()&&state.sub==='quick')recovery208(sp,date,q,gen,ps,null,[]);return false}}")
 h=h.replace('Paste team matchups or ask for scheduled matches, for example: Analyze five Soccer matches tomorrow.', 'Enter a matchup, or leave the box empty to search the selected date.')
 h=h.replace('Enter matches or a scheduling request. Click Search Matches to inspect the verified schedule, then Analyze Matches to check model eligibility.','Select a game from the schedule, then choose Predict Now.')
 source=change(old[ROUTER].decode(),'T207_MATCH_AVAILABILITY','T208_WINNER_NAMES').encode()+b'\n\n'+Path(__file__).with_name('calendar208.py').read_bytes()
 compile(source,ROUTER,'exec')
 return {JS:s.encode(),HTML:h.encode(),ROUTER:source}
