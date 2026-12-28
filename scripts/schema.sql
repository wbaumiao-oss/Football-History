CREATE TABLE IF NOT EXISTS matches (source TEXT NOT NULL, source_match_id TEXT NOT NULL, match_date TEXT NOT NULL, competition TEXT NOT NULL DEFAULT '', season TEXT NOT NULL DEFAULT '', home_team TEXT NOT NULL, away_team TEXT NOT NULL, home_score INTEGER, away_score INTEGER, status TEXT NOT NULL DEFAULT 'final', updated_at TEXT NOT NULL, PRIMARY KEY(source,source_match_id));
CREATE INDEX IF NOT EXISTS idx_matches_date ON matches(match_date);
CREATE INDEX IF NOT EXISTS idx_matches_comp ON matches(competition);
CREATE INDEX IF NOT EXISTS idx_matches_teams ON matches(home_team,away_team);