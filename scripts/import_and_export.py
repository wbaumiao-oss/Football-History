#!/usr/bin/env python3
import csv,io,json,os,sqlite3,urllib.request,time,zipfile,re,unicodedata
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; DB=ROOT/"data/football_history.sqlite3"; OUT=ROOT/"data/matches.json"
UA="FootballHistory/1.0 (public open-data archive)"
def get(url):
 headers={"User-Agent":UA}
 token=os.environ.get("GITHUB_TOKEN")
 if token:headers["Authorization"]="Bearer "+token
 req=urllib.request.Request(url,headers=headers)
 with urllib.request.urlopen(req,timeout=120) as r:return r.read()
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
  archive=zipfile.ZipFile(io.BytesIO(get("https://codeload.github.com/openfootball/football.json/zip/refs/heads/master")))
  paths=[p for p in archive.namelist() if p.endswith(".json") and len(p.split("/"))>=3 and p.split("/")[1][:4].isdigit() and p.split("/")[1][:4]>="1950"]
  total=0
  for p in paths:
   try:
    data=json.loads(archive.read(p).decode("utf-8")); season=p.split("/")[1]
    if isinstance(data,dict):
     comp=data.get("name",p.split("/")[-1]); match_rows=data.get("matches",[])
    elif isinstance(data,list):
     comp=p.split("/")[-1].removesuffix(".json"); match_rows=data
    else:
     print("WARN unsupported OpenFootball format:",p); continue
    for i,m in enumerate(match_rows):
     sc=m.get("score") or {}
     if isinstance(sc,dict): ft=sc.get("ft") or []
     elif isinstance(sc,list): ft=sc
     else: ft=[]
     hs=ft[0] if len(ft)>0 else None; aws=ft[1] if len(ft)>1 else None
     put("openfootball-json",m.get("id") or f"{p}-{i}",m.get("date"),comp,season,m.get("team1"),m.get("team2"),hs,aws,"final" if hs is not None and aws is not None else "scheduled");total+=1
   except Exception as e:print("WARN",p,e)
  print("OpenFootball files:",len(paths),"matches:",total)
 except Exception as e:print("WARN OpenFootball archive:",e)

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

 # Supplemental recent results: CC BY 4.0 dataset, 92 leagues / 42 countries.
 # It contains completed matches from 2023-2026; use it to fill gaps and broaden coverage.
 try:
  raw=get("https://raw.githubusercontent.com/ddevetak/football-results-dataset/main/football_results.csv")
  rows=csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
  n=0
  for i,r in enumerate(rows):
   d=(r.get("match_date") or "").strip()[:10]
   h=(r.get("home_team") or "").strip(); a=(r.get("away_team") or "").strip()
   try: hs=int(r.get("home_goals","")); aws=int(r.get("away_goals",""))
   except (ValueError,TypeError): continue
   league=(r.get("league_name") or r.get("league") or "Football")
   season=(r.get("season") or "")
   mid="|".join((d, r.get("league",""), h, a))
   put("football-charts-cc-by",mid,d,league,season,h,a,hs,aws,"final")
   n+=1
  print("Football-Charts CC BY 4.0 matches:",n)
 except Exception as e:print("WARN Football-Charts results dataset:",e)

 # Verified official corrections for fixtures whose upstream feeds still say "scheduled".
 # Each entry is manually checked against the cited official match report.
 try:
  overrides=json.loads((ROOT/"data/results_overrides.json").read_text(encoding="utf-8"))
  for r in overrides:
   # Reconcile the verified fixture against every provider row, even when an
   # upstream feed supplied a wrong date or left the match marked scheduled.
   # This prevents stale duplicate fixtures surviving beside the corrected row.
   home=r.get("home_team"); away=r.get("away_team")
   season=r.get("season")
   if home and away:
    con.execute("""UPDATE matches SET match_date=?,competition=?,season=?,home_score=?,away_score=?,status='final',updated_at=?
                   WHERE lower(home_team)=lower(?) AND lower(away_team)=lower(?)
                   AND (season=? OR season=? OR season IS NULL OR season='')""",
                (r.get("date"),r.get("competition"),season,r.get("home_score"),r.get("away_score"),
                 datetime.now(timezone.utc).isoformat(),home,away,season,season.replace("/","-") if season else season))
   put("official-results-correction",r.get("id"),r.get("date"),r.get("competition"),season,
       home,away,r.get("home_score"),r.get("away_score"),r.get("status","final"))
  con.commit()
  print("Official result corrections:",len(overrides))
 except Exception as e:print("WARN official result corrections:",e)

 con.commit()
 rows=con.execute("SELECT match_date,competition,home_team,away_team,home_score,away_score,status,season,source FROM matches WHERE match_date>='1950-01-01' ORDER BY match_date DESC").fetchall()
 def norm(v):
  v=unicodedata.normalize("NFKD",str(v or "")).encode("ascii","ignore").decode().lower()
  return re.sub(r"[^a-z0-9]+","",v)
 # Collapse duplicate rows from multiple providers, keeping a verified score over a blank fixture.
 merged={}
 for d,c,h,a,hs,aws,s,se,so in rows:
  key=(d,norm(h),norm(a))
  item={"date":d,"comp":c,"home":h,"away":a,"score":f"{hs} – {aws}" if hs is not None and aws is not None else "—","status":s,"season":se,"source":so}
  old=merged.get(key)
  if old is None or (old["score"]=="—" and item["score"]!="—"):
   merged[key]=item
 matches=sorted(merged.values(),key=lambda m:m["date"],reverse=True)
 generated=datetime.now(timezone.utc)
 OUT.write_text(json.dumps({"generated_at":generated.strftime("%Y-%m-%d %H:%M UTC"),"match_count":len(matches),"matches":matches},ensure_ascii=False,separators=(",",":")),encoding="utf-8")
 # Audit completed dates with missing scores. Keep a capped sample in the report,
 # while preserving exact totals and competition/year breakdowns.
 cutoff=generated.date().isoformat()
 missing=[m for m in matches if m["date"] < cutoff and m["score"]=="—"]
 by_comp={}
 by_year={}
 for m in missing:
  by_comp[m["comp"]]=by_comp.get(m["comp"],0)+1
  year=m["date"][:4]
  by_year[year]=by_year.get(year,0)+1
 report={"generated_at":generated.strftime("%Y-%m-%d %H:%M UTC"),
         "cutoff_exclusive":cutoff,"past_matches_total":sum(1 for m in matches if m["date"]<cutoff),
         "past_matches_missing_score":len(missing),
         "missing_by_year":dict(sorted(by_year.items())),
         "missing_by_competition":dict(sorted(by_comp.items(),key=lambda x:(-x[1],x[0]))),
         "missing_matches":missing,"missing_sample":missing[:1000]}
 (ROOT/"data/missing-results-report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
 print("Exported:",len(matches))
 print("Past matches without score:",len(missing),"of",report["past_matches_total"])
 print("Missing report written: data/missing-results-report.json")
 con.close()
if __name__=="__main__":main()