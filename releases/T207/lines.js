  const estimates=(p?.lines207||[]).filter(v=>v&&Number.isInteger(v.games)&&v.games>=3&&v.games<=10&&Number.isInteger(v.hits)&&v.hits>=0&&v.hits<=v.games&&display.has(v.market)&&!display.get(v.market));
  if(estimates.length){
   const box=mk('div');box.className='gs206-limited';
   box.append(mk('strong','Recent-form estimates'),mk('p',estimates.some(v=>v.one_side)?'Only one team has recent results. These counts are not probabilities.':'Based on up to five games per team. Shared games count once. These counts are not probabilities.'));
   for(const v of estimates){
    const lean=v.hits*2===v.games?'Even split':v.hits*2>v.games?'Lean yes':'Lean no';
    box.append(mk('p',v.market+' · '+lean+' ('+v.hits+' of '+v.games+' games)'))
   }
   section.append(box)
  }
