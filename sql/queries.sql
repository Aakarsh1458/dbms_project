-- Three distinct join types
SELECT p.name,t.name AS team FROM players p INNER JOIN active_roster r ON r.player_id=p.id INNER JOIN teams t ON t.id=r.team_id;
SELECT p.name,c.id FROM players p LEFT JOIN contracts c ON c.player_id=p.id;
SELECT t.name,r.player_id FROM active_roster r RIGHT JOIN teams t ON t.id=r.team_id;
-- Aggregates
SELECT season_id,COUNT(salary),SUM(salary),AVG(salary),MIN(salary),MAX(salary) FROM roster_salaries GROUP BY season_id;
-- Two nested queries
SELECT * FROM roster_salaries r WHERE salary>(SELECT AVG(salary) FROM roster_salaries WHERE season_id=r.season_id);
SELECT * FROM team_payroll t WHERE known_payroll=(SELECT MAX(known_payroll) FROM team_payroll WHERE season_id=t.season_id);
-- Reports
SELECT * FROM team_payroll ORDER BY season_id,known_payroll DESC;
SELECT team_id,season_id,position,COUNT(*) FROM active_roster GROUP BY team_id,season_id,position;
SELECT season_id,COUNT(*) FROM trades WHERE status='completed' GROUP BY season_id;
