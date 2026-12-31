
# T208. Schedule hints only. Confirm each date through the original /fixtures route.
_calendar208_cache={}
_calendar208_pending={}
@router.get('/calendar-t208')
async def calendar_t208(sport:str=Query(...),date:str=Query(...)):
 import asyncio,datetime as _dt,time as _tm
 from zoneinfo import ZoneInfo
 if sport not in SPORTS:raise HTTPException(422,'Unsupported sport')
 day=_date(date)
 today=_dt.datetime.now(ZoneInfo('America/Chicago')).date()
 start=max(day+_dt.timedelta(days=1),today)
 end=min(start+_dt.timedelta(days=364),today+_dt.timedelta(days=400))
 answer={'sport':sport,'date_local':day.isoformat(),'dates':[]}
 if sport=='soccer' or start>end:return answer
 key=(sport,start)
 cached=_calendar208_cache.get(key)
 if cached and cached[0]>_tm.monotonic():return dict(answer,dates=cached[1])
 async def lookup():
  try:
   from gs_t180_final_tabs import season_days
   days=await asyncio.wait_for(season_days(sport,start,(end-start).days+1,live,ROUTES[sport]),timeout=19)
   dates=sorted({d.isoformat() for d in days if type(d) is _dt.date and start<=d<=end})[:12]
   if len(_calendar208_cache)>=96:_calendar208_cache.pop(next(iter(_calendar208_cache)),None)
   _calendar208_cache[key]=(_tm.monotonic()+(300 if dates else 30),dates)
   return dates
  except Exception:return []
  finally:_calendar208_pending.pop(key,None)
 if key not in _calendar208_pending:
  if len(_calendar208_pending)>=6:return answer
  _calendar208_pending[key]=asyncio.create_task(lookup())
 return dict(answer,dates=await asyncio.shield(_calendar208_pending[key]))
