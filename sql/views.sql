CREATE OR REPLACE VIEW real_active_roster AS
SELECT season_id, team_id, player_id, jersey
FROM roster_memberships
WHERE left_on IS NULL;

CREATE OR REPLACE VIEW active_roster AS
SELECT effective.season_id, effective.team_id, p.id AS player_id, p.name, p.position,
       effective.jersey,
       CONCAT('https://cdn.nba.com/headshots/nba/latest/1040x760/', p.id, '.png') AS headshot_url
FROM (
    SELECT r.season_id, r.team_id, r.player_id, r.jersey
    FROM real_active_roster r
    LEFT JOIN simulated_roster s USING (season_id, player_id)
    WHERE s.player_id IS NULL
    UNION ALL
    SELECT season_id, team_id, player_id, NULL AS jersey
    FROM simulated_roster
) effective
JOIN players p ON p.id = effective.player_id;

CREATE OR REPLACE VIEW player_salaries AS
SELECT c.player_id, c.signing_team_id, cs.contract_id, cs.season_id, cs.salary
FROM contract_salaries cs
JOIN contracts c ON c.id = cs.contract_id;

CREATE OR REPLACE VIEW roster_salaries AS
SELECT r.season_id, r.team_id, r.player_id,
       CASE WHEN COUNT(p.contract_id) = 1 THEN MAX(p.salary) END AS salary
FROM active_roster r
LEFT JOIN player_salaries p ON p.player_id = r.player_id AND p.season_id = r.season_id
GROUP BY r.season_id, r.team_id, r.player_id;

CREATE OR REPLACE VIEW team_payroll AS
SELECT t.id AS team_id, s.id AS season_id, t.name, COUNT(r.player_id) AS roster_size,
       COUNT(r.salary) AS known_salaries, SUM(r.salary) AS known_payroll
FROM teams t
CROSS JOIN seasons s
LEFT JOIN roster_salaries r ON r.team_id = t.id AND r.season_id = s.id
GROUP BY t.id, s.id, t.name;

CREATE OR REPLACE VIEW team_cap_position AS
SELECT p.*, s.salary_cap, s.luxury_tax, s.first_apron, s.second_apron,
       CASE WHEN p.roster_size > 0 AND p.roster_size = p.known_salaries
            THEN s.salary_cap - p.known_payroll END AS simplified_cap_space,
       CASE WHEN p.roster_size > 0 AND p.roster_size = p.known_salaries
            THEN ROUND(100 * p.known_payroll / NULLIF(s.salary_cap, 0), 2)
            END AS cap_utilization_pct
FROM team_payroll p
JOIN seasons s ON s.id = p.season_id;

CREATE OR REPLACE VIEW expiring_contracts AS
SELECT c.*, p.name
FROM contracts c
JOIN players p ON p.id = c.player_id
WHERE c.end_date >= CURRENT_DATE;

CREATE OR REPLACE VIEW draft_asset_ownership AS
SELECT d.id, d.draft_year, d.round_no, d.original_team_id,
       d.current_team_id AS real_team_id, COALESCE(s.team_id, d.current_team_id) AS current_team_id,
       d.source, d.retrieved_on
FROM draft_picks d
LEFT JOIN simulated_picks s ON s.pick_id = d.id;

CREATE OR REPLACE VIEW team_profiles AS
SELECT t.*, d.conference
FROM teams t LEFT JOIN divisions d ON d.name = t.division;
