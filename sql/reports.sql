-- Report 1 · Payroll ranking and coverage
SELECT * FROM team_cap_position WHERE season_id = @season ORDER BY known_payroll DESC, team_id;

-- Report 2 · Roster composition
SELECT t.abbreviation, a.position, COUNT(*) AS player_count
FROM active_roster a JOIN teams t ON t.id = a.team_id
WHERE a.season_id = @season
GROUP BY t.id, t.abbreviation, a.position ORDER BY t.abbreviation, a.position;

-- Report 3 · Contract expiry watch
SELECT player_id, name, end_date, free_agency_type
FROM expiring_contracts ORDER BY end_date, player_id;

-- Report 4 · Draft ownership by team
SELECT t.abbreviation, d.draft_year, d.round_no, COUNT(*) AS pick_count
FROM draft_asset_ownership d JOIN teams t ON t.id = d.current_team_id
GROUP BY t.id, t.abbreviation, d.draft_year, d.round_no
ORDER BY d.draft_year, d.round_no, t.abbreviation;
