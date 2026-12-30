function failure207(f,ms,e){
 return {fixture:fname(f),game206:f.fixture_key,failure207:true,changed207:!!e.changed207,f207:f,markets207:ms.slice()}
}
function summary207(total,failed){
 return (total-failed)+' of '+total+' matches checked.'+(failed?' '+failed+' could not be loaded.':'')
}
async function predictFixture(f,markets){
 const gen=S.generation;
 for(let attempt=0;attempt<2;attempt++){
  let d;
  try{
   const url=API+'/predict?'+new URLSearchParams({sport:f.sport,date:f.date_local,event_id:f.event_id,markets:markets.join(',')});
   const c=new AbortController(),t=setTimeout(()=>c.abort(),180000);
   try{
    const response=await fetch(url,{signal:c.signal,cache:'no-store'});
    if(!response.ok)throw Object.assign(Error('Request failed'),{stop207:![408,502,503,504].includes(response.status),changed207:[404,409,422].includes(response.status)});
    d=await response.json()
   }finally{clearTimeout(t)}
  }catch(e){
   if(attempt||e.stop207||gen!==S.generation)throw e;
   await new Promise(resolve=>setTimeout(resolve,800));
   if(gen!==S.generation||day()!==f.date_local||sport()!==f.sport||Date.parse(f.kickoff_utc)<=Date.now())throw e;
   continue
  }
  let rows;
  try{rows=responseRows205(d,f)}catch(e){e.changed207=true;throw e}
  if(!rows.length)throw Error('Empty response');
  return rows
 }
}
async function retry207(record){
 if(S.busy||!context()||!S.rows.includes(record))return;
 const f=record.f207,gen=S.generation,key=S.key;
 S.busy=true;status('Checking '+fname(f)+'…');
 try{
  let rows;
  try{rows=await predictFixture(f,record.markets207)}catch(e){rows=[failure207(f,record.markets207,e)]}
  if(gen!==S.generation||key!==S.key||!active()||state.sub!=='quick')return;
  const i=S.rows.indexOf(record);if(i<0)return;
  S.rows.splice(i,1,...rows);draw();status(summary207(S.queue.length,S.rows.filter(r=>r.failure207).length))
 }finally{S.busy=false}
}
