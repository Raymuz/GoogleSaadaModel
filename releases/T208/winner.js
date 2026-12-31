// T208. Format only the visible selection. Keep market IDs and probability keys intact.
function selection208(f,market,value,preferred=''){
 const sp=String(f?.sport||'').toLowerCase(),hoops=['nba','wnba','ncaa_men','ncaa_women'].includes(sp);
 const home=String(f?.home_team||'').trim(),away=String(f?.away_team||'').trim();
 const named=home&&away&&home.toLowerCase()!==away.toLowerCase();
 const h=named?home:'Home team',a=named?away:'Away team';
 const draw=sp==='nfl'?'Tie':'Draw';
 const norm=x=>String(x??'').toLowerCase().replace(/_/g,' ').replace(/\s+/g,' ').trim();
 const label=label206(preferred)||label206(market),key=norm(label206(market)),alt=norm(label);
 const as=v=>({label,item:v});
 const v=String(value??'').trim(),k=norm(v);
 const line=[key,alt].map(t=>t.match(/^(?:(?:game total|total points|total goals|over\/under total)\s*\/\s*)?(?:(?:game )?total(?: points| goals)?\s+(?:over|under|over\/under)?\s*|[ou] )([0-9]+)(?:[ .]([0-9]+))?$/)).find(Boolean);
 if(line){
  const n=line[1]+(line[2]?'.'+line[2]:'');
  const half=line[2]==='5';
  const title=(sp==='soccer'?'Total goals ':'Total points ')+n;
  const direction=/^(?:under|u |total under)/.test(key)?'Under':'Over';
  const below=half?'Under':'Under or equal';
  const pos=direction==='Under'?'Under':'Over',neg=direction==='Under'?(half?'Over':'Over or equal'):below;
  if(/^(?:yes|true|1(?:\.0)?)$/.test(k))return {label:title,item:pos};
  if(/^(?:no|false|0(?:\.0)?)$/.test(k))return {label:title,item:neg};
  const direct=k.match(/^(over|under)( or equal)?(?: (\d+(?:\.\d+)?))?$/);
  if(direct&&(!direct[3]||direct[3]===n))return {label:title,item:(direct[1]==='over'?'Over':'Under')+(direct[2]&&!half?' or equal':'')};
 }
 const binaryHome=/^(?:home win|home team win|home wins)(?: \(nfl\))?$/;
 const binaryAway=/^(?:away win|away team win|away wins|derived away binary|derived away)$/;
 const general=/^(?:match winner|game winner|winner|moneyline|money line|match result|result3|1x2|1x2 \/ match result|match winner \/ 1x2|match result \(1x2\)|match result including overtime|first.half (?:winner|result)|second.half (?:winner|result)|first.half result including tie|nfl half result|nfl three way result.*|nfl first.half winner.*)$/;
 const type=[key,alt].find(t=>binaryHome.test(t)||binaryAway.test(t)||general.test(t)||['draw','tie'].includes(t));
 if(!type)return as(outcome206(label,value));
 const isH=binaryHome.test(type),isA=binaryAway.test(type),isD=['draw','tie'].includes(type);
 const partial=/half/.test(type);
 const title=isD?draw:partial?label:hoops?'Match winner':isH?'Home team result':isA?'Away team result':'Match result';
 const pick=item=>({label:title,item});
 const againstHome=hoops?a:(sp==='soccer'||sp==='nfl'?a+' or '+draw.toLowerCase():h+' does not win');
 const againstAway=hoops?h:(sp==='soccer'||sp==='nfl'?h+' or '+draw.toLowerCase():a+' does not win');
 if(!k)return pick('');
 if(named&&[norm(h),norm(a)].includes(k))return pick(k===norm(h)?h:a);
 if(/^(home|home win|home wins|home team|home team wins|h)$/.test(k))return pick(h);
 if(/^(away|away win|away wins|away team|away team wins|a)$/.test(k))return pick(a);
 if(/^(draw|tie|d|x|t)$/.test(k))return pick(draw);
 if(/^(home does not win|not home win|no home win|away or draw|draw or away win|away win or draw|away win or tie)$/.test(k))return pick(againstHome);
 if(/^(away does not win|not away win|no away win|home or draw|home win or draw|home win or tie)$/.test(k))return pick(againstAway);
 if(/^(no draw|not a draw|not draw|no tie|home or away win)$/.test(k))return pick('Either team wins');
 const yes=/^(yes|true|y|1(?:\.0)?)$/.test(k),no=/^(no|false|n|0(?:\.0)?)$/.test(k);
 if(yes||no){
  if(isD)return pick(yes?draw:'Either team wins');
  if(isA)return pick(yes?a:againstAway);
  if(isH)return pick(yes?h:againstHome);
  // For these single-winner labels the application dispatches home_win.
  if(!partial&&/^(?:match winner|game winner|moneyline|money line|winner)$/.test(type)&&(hoops||sp==='nfl'))return pick(yes?h:againstHome);
 }
 // Numeric multiclass codes have no safe meaning without a decoded label.
 return pick('Winner unavailable');
}
function agent208(data){
 const sp=String(data.sport||'').toLowerCase();
 let match=null;
 return String(data.reply||'').split('\n').map(line=>{
  const pair=line.match(/^([^\n]+?) vs ([^\n]+?) — /i);
  if(pair){match={sport:sp,home_team:pair[1],away_team:pair[2]};return line}
  if(!match)return line;
  return line.split('; ').map(part=>{
   const fields=part.match(/^([^:]+):\s*([^:]+?)(\s+(?:—\s*\d+(?:\.\d+)?%|\(\d+(?:\.\d+)?%\)))\s*$/);
   if(!fields)return part;
   const r=selection208(match,fields[1],fields[2]);
   if(!r.label||!r.item||!/^(?:Match winner|Match result|Home team result|Away team result|Total points |Total goals |Draw$|Tie$|First.half (?:winner|result)|Second.half result)/i.test(r.label))return part;
   return r.label+': '+r.item+fields[3]
  }).join('; ')
 }).join('\n')
}
window.gs208Choice=selection208;
window.gs208Agent=agent208;

// Include a recommended choice even when its stored key differs from the manual menu.
window.gs208Options=(entry,choices)=>{
 const saved=entry.outcome_preference;
 if(!saved||entry.recommendation_choice?.outcome!==saved||entry.recommendation_choice?.market!==entry.market||choices.includes(saved))return choices;
 const text=v=>selection208(entry.fixture,entry.market,v).item;
 const name=text(saved);
 if(!name||name==='Winner unavailable')return choices;
 return [...choices.filter((c,i)=>i===0||text(c)!==name),saved]
};
