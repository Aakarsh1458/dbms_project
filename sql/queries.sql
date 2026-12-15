-- MySQL 8 demo. Choose the season, then select a real player or use the clearly labelled test data.
SET @season = 2026;

-- INNER JOIN: active roster with franchise and player IDs.
SELECT t.name AS team, a.player_id, a.name AS player, a.jersey
FROM active_roster a INNER JOIN teams t ON t.id = a.team_id
WHERE a.season_id = @season ORDER BY team, player;

-- LEFT JOIN: salary availability per roster slot.
SELECT a.team_id, a.name, s.salary
FROM active_roster a LEFT JOIN roster_salaries s USING (team_id, season_id, player_id)
WHERE a.season_id = @season ORDER BY a.name;

-- RIGHT JOIN: every franchise, including franchises that have no known salaries.
SELECT t.abbreviation, COUNT(r.salary) AS known_salaries
FROM roster_salaries r RIGHT JOIN teams t ON r.team_id = t.id AND r.season_id = @season
GROUP BY t.id, t.abbreviation ORDER BY known_salaries DESC, t.abbreviation;

-- SELF JOIN: compare teams that share a division.
SELECT a.abbreviation, b.abbreviation AS divisional_peer
FROM teams a JOIN teams b ON b.division = a.division AND a.id < b.id
ORDER BY a.abbreviation, b.abbreviation;

-- Aggregate and HAVING: rank coverage for groups with at least one known salary.
SELECT team_id, COUNT(salary) AS known_count, SUM(salary) AS total, AVG(salary) AS mean,
       MIN(salary) AS minimum, MAX(salary) AS maximum
FROM roster_salaries WHERE season_id = @season
GROUP BY team_id HAVING COUNT(salary) > 0 ORDER BY total DESC, team_id;

-- Nested query: salaries above the league average for the selected season.
SELECT player_id, team_id, salary FROM roster_salaries
WHERE season_id = @season AND salary > (SELECT AVG(salary) FROM roster_salaries WHERE season_id = @season)
ORDER BY salary DESC, player_id;

-- Correlated query: find players earning above their own roster's average.
SELECT r.player_id, r.team_id, r.salary FROM roster_salaries r
WHERE r.season_id = @season AND r.salary > (
    SELECT AVG(peer.salary) FROM roster_salaries peer
    WHERE peer.season_id = r.season_id AND peer.team_id = r.team_id
)
ORDER BY r.team_id, r.salary DESC;

-- CRUD demo on an explicitly synthetic, unreferenced player in the dedicated test DB.
START TRANSACTION;
INSERT INTO players (id,name,position) VALUES (990000101,'Synthetic Demo Player','G');
SELECT id,name,position FROM players WHERE id=990000101;
UPDATE players SET position='F' WHERE id=990000101;
DELETE FROM players WHERE id=990000101;
ROLLBACK;
