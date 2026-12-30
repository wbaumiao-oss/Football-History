#!/usr/bin/env python3
"""Supplement Football History with the open-matchday 2026/27 league CSV registry."""
import csv, io, json, re, time, unicodedata, urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/matches.json"
REPORT = ROOT / "data/source-coverage-report.json"
BASE = "https://raw.githubusercontent.com/oladeeayo/open-matchday/master"
UA = "FootballHistory/1.0 (open-matchday supplemental importer)"
CALENDAR_PREFIXES = {"ARG", "BRA", "CHN", "JPN", "MEX", "PER", "USA", "SWE", "NOR"}

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=45) as r:
        return r.read().decode("utf-8-sig")

def norm(value):
    value = unicodedata.normalize("NFKD", str(value or "")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "", value)

def csv_rows(text):
    return list(csv.DictReader(io.StringIO(text)))

def main():
    index = get(BASE + "/LEAGUE_INDEX.md")
    leagues = []
    for line in index.splitlines():
        if not line.startswith("| `"): continue
        cells = [x.strip().strip("`") for x in line.strip().strip("|").split("|")]
        if len(cells) >= 2 and cells[0] and cells[1] and cells[0] != "Folder":
            leagues.append((cells[0], cells[1]))

    jobs = []
    for folder, league in leagues:
        for kind in ("results", "fixtures"):
            jobs.append((folder, league, kind, f"{BASE}/data/{folder}/{kind}_2627.csv"))

    fetched = []
    errors = []
    with ThreadPoolExecutor(max_workers=10) as pool:
        future_map = {pool.submit(get, url): (folder, league, kind, url)
                      for folder, league, kind, url in jobs}
        for future in as_completed(future_map):
            folder, league, kind, url = future_map[future]
            try:
                fetched.append((folder, league, kind, csv_rows(future.result())))
            except Exception as exc:
                errors.append({"league": league, "file": kind, "error": str(exc)[:180]})

    payload = json.loads(OUT.read_text(encoding="utf-8"))
    matches = payload.get("matches", [])
    by_key = {(m.get("date"), norm(m.get("home")), norm(m.get("away"))): m for m in matches}
    stats = {}
    added = 0
    score_fills = 0
    for folder, league, kind, rows in fetched:
        prefix = folder.split("_", 1)[0]
        season_default = "2026" if prefix in CALENDAR_PREFIXES else "2026/27"
        st = stats.setdefault(league, {"results_rows": 0, "fixture_rows": 0, "added": 0, "score_fills": 0})
        for row in rows:
            date = (row.get("date") or "").strip()[:10]
            home = (row.get("home") or "").strip()
            away = (row.get("away") or "").strip()
            if not date or not home or not away: continue
            if kind == "results": st["results_rows"] += 1
            else: st["fixture_rows"] += 1
            try:
                hs = int(row.get("ft_home")) if row.get("ft_home") not in (None, "") else None
                aws = int(row.get("ft_away")) if row.get("ft_away") not in (None, "") else None
            except (TypeError, ValueError):
                hs = aws = None
            status = "final" if hs is not None and aws is not None else "scheduled"
            season = season_default
            key = (date, norm(home), norm(away))
            item = {"date": date, "comp": league, "home": home, "away": away,
                    "score": f"{hs} – {aws}" if hs is not None and aws is not None else "—",
                    "status": status, "season": season, "source": "open-matchday"}
            old = by_key.get(key)
            if old is None:
                by_key[key] = item
                added += 1
                st["added"] += 1
            elif old.get("score") in ("", "—", None) and item["score"] != "—":
                old.update({"score": item["score"], "status": "final"})
                if not old.get("season"): old["season"] = season
                score_fills += 1
                st["score_fills"] += 1
            # Existing scored records are deliberately not overwritten by this supplemental feed.

    merged = sorted(by_key.values(), key=lambda m: m.get("date", ""), reverse=True)
    generated = datetime.now(timezone.utc)
    payload["generated_at"] = generated.strftime("%Y-%m-%d %H:%M UTC")
    payload["match_count"] = len(merged)
    payload["matches"] = merged
    OUT.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    report = {
        "generated_at": generated.strftime("%Y-%m-%d %H:%M UTC"),
        "provider": "open-matchday",
        "registry_competitions": len(leagues),
        "files_found": len(fetched),
        "leagues_with_data": len(stats),
        "added_matches_or_fixtures": added,
        "filled_missing_scores": score_fills,
        "per_league": dict(sorted(stats.items())),
        "fetch_errors": errors
    }
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"open-matchday registry={len(leagues)} files={len(fetched)} leagues={len(stats)} added={added} score_fills={score_fills} errors={len(errors)}")
    if len(stats) < 30:
        raise RuntimeError(f"Only {len(stats)} leagues returned data; refusing to publish a partial provider outage.")

if __name__ == "__main__":
    main()
