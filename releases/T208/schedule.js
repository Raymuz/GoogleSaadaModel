const examples208={wnba:'Indiana Fever vs New York Liberty',nba:'Phoenix Suns vs New York Knicks',nfl:'Dallas Cowboys vs Philadelphia Eagles',ncaa_men:'Duke vs North Carolina',ncaa_women:'UConn vs South Carolina',soccer:'Arsenal vs Chelsea'};
function valid208(d,sp,date){
 if(d?.sport!==sp||d.date_local!==date||!Array.isArray(d.fixtures))throw Error('Unconfirmed schedule');
 const items=new Map(),bad=new Set();
 for(const f of d.fixtures){
  if(f?.sport!==sp||f.date_local!==date||!f.fixture_key||!f.event_id||!f.home_team||!f.away_team||!Number.isFinite(Date.parse(f.kickoff_utc)))continue;
  const key=f.fixture_key,old=items.get(key);
  if(old&&['event_id','home_team','away_team','home_provider_id','away_provider_id','kickoff_utc'].some(k=>old[k]!==f[k]))bad.add(key);
  items.set(key,f)
 }
 for(const k of bad)items.delete(k);
 return [...items.values()]
}
function recovery208(sp,date,q,gen,ps,d,arr){
 const panel=id('gsT123CPanel');
 if(!panel||S.generation!==gen||day()!==date||sport()!==sp)return;
 const name=state.sport;
 const partial=!d||['partial_provider_coverage','provider_unavailable'].includes(d.provider_status)||d.fixtures.length>arr.length||d.total_matched>d.count;
 status(ps.length&&arr.length?'No matching teams found for '+date+'.'+(partial?' The schedule is incomplete.':''):
 partial?'We couldn’t verify the '+name+' schedule for '+date+'. Some schedule information was unavailable.':
 'No '+name+' games were listed for '+date+'.');
 const box=mk('div');box.id='gs208Recovery';box.style.cssText='display:flex;flex-wrap:wrap;gap:8px;margin-top:10px';
 const current=()=>box.isConnected&&gen===S.generation&&active()&&state.sub==='quick'&&sport()===sp&&day()===date;
 const retry=button('Retry this date',()=>{if(current()&&!S.busy)void search()});
 const find=button(ps.length?'Find upcoming matchups':'Find upcoming games',async()=>{
  if(!current()||S.busy||find.disabled)return;
  const unchanged=()=>q===(id('matchQuery')?.value||'');
  if(!unchanged()){status('Select Search Matches to use the edited request.');return}
  find.disabled=true;box.querySelector('[data-open-day]')?.remove();
  status('Checking upcoming '+name+' dates…');
  const base=plus(date,1)<today()?today():plus(date,1);
  const deadline=Date.now()+45000;
  const probe=async(path,when,ms)=>{
   const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),Math.min(ms,Math.max(1,deadline-Date.now())));
   try{
    const r=await fetch(API+path+'?'+new URLSearchParams({sport:sp,date:when,...(path==='/fixtures'?{limit:1000}:{})}),{signal:controller.signal,cache:'no-store'});
    if(!r.ok)throw Error('Unavailable');return await r.json()
   }finally{clearTimeout(timer)}
  };
  try{
   let hints=[];
   if(sp!=='soccer')try{
    const h=await probe('/calendar-t208',date,21500);
    if(h.sport===sp&&h.date_local===date&&Array.isArray(h.dates))hints=h.dates.filter(k=>/^20\d\d-\d\d-\d\d$/.test(k)&&k>=base&&k<=plus(base,364)&&plus(k,0)===k).sort()
   }catch{}
   const options=[...new Set([...hints,...hints.slice(0,2).map(k=>plus(k,1)),...Array.from({length:7},(_,i)=>plus(base,i))])].slice(0,7);
   let checked=0;
   for(const when of options){
    if(!current()||!unchanged()||Date.now()>=deadline)break;
    let games;
    try{
     const r=await probe('/fixtures',when,9500);
     games=valid208(r,sp,when).filter(f=>Date.parse(f.kickoff_utc)>Date.now()&&(!ps.length||ps.some(pair=>match(f,pair))));
     checked++
    }catch{continue}
    if(!current()||!unchanged())break;
    if(!games.length)continue;
    const next=button('Show '+when,()=>{
     if(!current()||S.busy)return;
     if(!unchanged()){status('Search again to use the edited request.');return}
     const field=id('matchQuery'),selected=[...S.markets];
     const cleaned=q.replace(/\b(?:today|tomorrow|20\d{2}-\d{2}-\d{2})\b/gi,'').replace(/\bon\s*$/gim,'').trim();
     id('gdate').value=when;
     if(day()!==when)return;
     field.value=cleaned;state.quick.prompt=cleaned;
     context();S.markets=new Set(selected);sync();
     void search()
    });
    next.dataset.openDay=when;box.append(next);
    status('Found '+games.length+' upcoming '+name+(games.length===1?' game':' games')+' on '+when+'. '+fname(games[0])+(games.length>1?' and more.':'.')+' Your selected date is still '+date+'.');
    return
   }
   if(current())status(!unchanged()?'Select Search Matches to use the edited request.':checked?'No upcoming game was confirmed on the '+checked+' dates checked. Choose another match date or retry.':'The schedule is still unavailable. Try again or select another match date.')
  }finally{if(current())find.disabled=false}
 });
 box.append(retry,find);panel.append(box)
}
