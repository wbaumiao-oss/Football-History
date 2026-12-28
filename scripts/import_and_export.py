#!/usr/bin/env python3
import csv,io,json,os,sqlite3,urllib.request,time
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; DB=ROOT/"data/football_history.sqlite3"; OUT=ROOT/"data/matches.json"
UA="FootballHistory/1.0 (public open-data archive)"
def get(url):
 headers={"User-Agent":UA}
 token=os.environ.get("GITHUB_TOKEN")
 if token:headers["Authorization"]="Bearer "+token
 req=urllib.request.Request(url,headers=headers)
 with urllib.request.urlopen(req,timeout=45) as r:return r.read()
def main():
 DB.parent.mkdir(exist_ok=True); con=sqlite3.connect(DB); con.executescript((ROOT/"scripts/schema.sql").read_text())
 def put(src,mid,date,comp,season,home,away,hs,aws,status="final"):
  if not date or not home or not away:return
  con.execute("""INSERT INTO matches VALUES(?,?,?,?,?,?,?,?,?,?,?) ON CONFLICT(source,source_match_id) DO UPDATE SET match_date=excluded.match_date,competition=excluded.competition,season=excluded.season,home_team=excluded.home_team,away_team=excluded.away_team,home_score=excluded.home_score,away_score=excluded.away_score,status=excluded.status,updated_at=excluded.updated_at""",(src,str(mid),str(date)[:10],comp or "",season or "",home,away,hs,aws,status,datetime.now(timezone.utc).isoformat()))
 try:
  rows=csv.DictReader(io.StringIO(get("https://raw.githubusercontent.com/martj42/international_results/master/results.csv").decode("utf-8-sig")))
  n=0
  for i,r in enumerate(rows):
   d=r.get("date","")
   if not d or d[:4]<"1950":continue
   try: hs=int(r["home_score"]); aws=int(r["away_score"])
   except (ValueError,TypeError,KeyError):hs=aws=None
   h=r.get("home_team"); a=r.get("away_team")
   put("martj42-international",r.get("match_id") or f"{d}-{i}",d,r.get("tournament","International"),"",h,a,hs,aws);n+=1
  print("International matches:",n)
 except Exception as e:print("WARN international dataset:",e)
 try:
  tree=json.loads(get("https://api.github.com/repos/openfootball/football.json/git/trees/master?recursive=1"))
  paths=[x["path"] for x in tree.get("tree",[]) if x["path"].endswith(".json") and x["path"][:4].isdigit() and x["path"][:4]>="1950" and "/" in x["path"]]
  total=0
  for p in paths:
   try:
    data=json.loads(get("https://raw.githubusercontent.com/openfootball/football.json/master/"+p)); season=p.split("/")[0]; comp=data.get("name",p.split("/")[-1])
    for i,m in enumerate(data.get("matches",[])):
     sc=m.get("score") or {}; ft=sc.get("ft") or []; hs=ft[0] if len(ft)>0 else None; aws=ft[1] if len(ft)>1 else None
     put("openfootball-json",m.get("id") or f"{p}-{i}",m.get("date"),comp,season,m.get("team1"),m.get("team2"),hs,aws,"final" if hs is not None and aws is not None else "scheduled");total+=1
   except Exception as e:print("WARN",p,e)
  print("OpenFootball matches:",total)
 except Exception as e:print("WARN OpenFootball tree:",e)
 try:
  season=datetime.now(timezone.utc).year; total=0; league_total=0
  leagues=json.loads(get(f"https://api.openligadb.de/getavailableleagues/{season}"))
  seen=set()
  for league in leagues:
   shortcut=league.get("leagueShortcut")
   league_season=str(league.get("leagueSeason") or season)
   name=league.get("leagueName") or shortcut or "League"
   sport=league.get("sport") or {}
   sport_name=str(sport.get("sportName") or "").lower() if isinstance(sport,dict) else ""
   if not shortcut or (sport_name and not any(x in sport_name for x in ("football","soccer","fußball","fussball"))):continue
   key=(shortcut,league_season)
   if key in seen:continue
   seen.add(key); league_total+=1
   try:
    data=json.loads(get(f"https://api.openligadb.de/getmatchdata/{shortcut}/{league_season}"))
    for m in data:
     res=m.get("matchResults") or []
     fin=next((x for x in res if x.get("resultTypeID")==2),res[-1] if res else {})
     team1=m.get("team1") or {}; team2=m.get("team2") or {}
     match_date=(m.get("matchDateTimeUTC") or m.get("matchDateTime") or "")[:10]
     put("openligadb",m.get("matchID"),match_date,m.get("leagueName") or name,league_season,team1.get("teamName"),team2.get("teamName"),fin.get("pointsTeam1"),fin.get("pointsTeam2"),"final" if m.get("matchIsFinished") else "scheduled")
     total+=1
    time.sleep(1.05)
   except Exception as e:print("WARN OpenLigaDB",shortcut,league_season,e)
  print("OpenLigaDB current-season leagues:",league_total,"matches:",total)
 except Exception as e:print("WARN OpenLigaDB:",e)

 con.commit()
 rows=con.execute("SELECT match_date,competition,home_team,away_team,home_score,away_score,status,season,source FROM matches WHERE match_date>='1950-01-01' ORDER BY match_date DESC").fetchall()
 matches=[{"date":d,"comp":c,"home":h,"away":a,"score":f"{hs} – {aws}" if hs is not None and aws is not None else "—","status":s,"season":se,"source":so} for d,c,h,a,hs,aws,s,se,so in rows]
 OUT.write_text(json.dumps({"generated_at":datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),"match_count":len(matches),"matches":matches},ensure_ascii=False,separators=(",",":")),encoding="utf-8")
 print("Exported:",len(matches));con.close()
if __name__=="__main__":main()