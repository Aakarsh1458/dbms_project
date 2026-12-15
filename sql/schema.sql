CREATE TABLE IF NOT EXISTS teams (
 id BIGINT PRIMARY KEY, name VARCHAR(100) NOT NULL, abbreviation VARCHAR(4) NOT NULL UNIQUE, city VARCHAR(80) NOT NULL, logo_url VARCHAR(300) NOT NULL
);
CREATE TABLE IF NOT EXISTS players (
 id BIGINT PRIMARY KEY, name VARCHAR(100) NOT NULL, position VARCHAR(20), headshot_url VARCHAR(300) NOT NULL
);
CREATE TABLE IF NOT EXISTS seasons (
 id INT PRIMARY KEY, label VARCHAR(10) NOT NULL UNIQUE, salary_cap DECIMAL(15,2), CHECK (salary_cap >= 0)
);
CREATE TABLE IF NOT EXISTS contracts (
 id BIGINT AUTO_INCREMENT PRIMARY KEY, player_id BIGINT NOT NULL, signing_team_id BIGINT NOT NULL, start_date DATE NOT NULL, end_date DATE NOT NULL, source VARCHAR(255) NOT NULL, CHECK(end_date >= start_date), FOREIGN KEY(player_id) REFERENCES players(id), FOREIGN KEY(signing_team_id) REFERENCES teams(id)
);
CREATE TABLE IF NOT EXISTS contract_salaries (
 contract_id BIGINT NOT NULL, season_id INT NOT NULL, salary DECIMAL(15,2) NOT NULL CHECK(salary >= 0), PRIMARY KEY(contract_id,season_id), FOREIGN KEY(contract_id) REFERENCES contracts(id), FOREIGN KEY(season_id) REFERENCES seasons(id)
);
CREATE TABLE IF NOT EXISTS roster_memberships (
 id BIGINT AUTO_INCREMENT PRIMARY KEY, player_id BIGINT NOT NULL, team_id BIGINT NOT NULL, season_id INT NOT NULL, joined_on DATE NOT NULL, left_on DATE, active_player BIGINT GENERATED ALWAYS AS (CASE WHEN left_on IS NULL THEN player_id ELSE NULL END) STORED, UNIQUE(active_player,season_id), CHECK(left_on IS NULL OR left_on >= joined_on), FOREIGN KEY(player_id) REFERENCES players(id), FOREIGN KEY(team_id) REFERENCES teams(id), FOREIGN KEY(season_id) REFERENCES seasons(id)
);
CREATE TABLE IF NOT EXISTS trades (
 id BIGINT AUTO_INCREMENT PRIMARY KEY, season_id INT NOT NULL, created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP, status VARCHAR(20) NOT NULL DEFAULT 'proposed', CHECK(status IN ('proposed','completed','rejected')), FOREIGN KEY(season_id) REFERENCES seasons(id)
);
CREATE TABLE IF NOT EXISTS trade_teams (
 trade_id BIGINT NOT NULL, team_id BIGINT NOT NULL, PRIMARY KEY(trade_id,team_id), FOREIGN KEY(trade_id) REFERENCES trades(id), FOREIGN KEY(team_id) REFERENCES teams(id)
);
CREATE TABLE IF NOT EXISTS trade_players (
 trade_id BIGINT NOT NULL, player_id BIGINT NOT NULL, from_team_id BIGINT NOT NULL, to_team_id BIGINT NOT NULL, PRIMARY KEY(trade_id,player_id), FOREIGN KEY(player_id) REFERENCES players(id), FOREIGN KEY(trade_id,from_team_id) REFERENCES trade_teams(trade_id,team_id), FOREIGN KEY(trade_id,to_team_id) REFERENCES trade_teams(trade_id,team_id), CHECK(from_team_id <> to_team_id)
);
CREATE TABLE IF NOT EXISTS draft_picks (
 id BIGINT AUTO_INCREMENT PRIMARY KEY, draft_year INT NOT NULL, round_no INT NOT NULL CHECK(round_no IN (1,2)), original_team_id BIGINT NOT NULL, current_team_id BIGINT NOT NULL, UNIQUE(draft_year,round_no,original_team_id), FOREIGN KEY(original_team_id) REFERENCES teams(id), FOREIGN KEY(current_team_id) REFERENCES teams(id)
);
CREATE TABLE IF NOT EXISTS trade_picks (
 trade_id BIGINT NOT NULL, pick_id BIGINT NOT NULL, from_team_id BIGINT NOT NULL, to_team_id BIGINT NOT NULL, PRIMARY KEY(trade_id,pick_id), FOREIGN KEY(pick_id) REFERENCES draft_picks(id), FOREIGN KEY(trade_id,from_team_id) REFERENCES trade_teams(trade_id,team_id), FOREIGN KEY(trade_id,to_team_id) REFERENCES trade_teams(trade_id,team_id), CHECK(from_team_id <> to_team_id)
);
CREATE OR REPLACE VIEW active_roster AS SELECT r.season_id,r.team_id,p.id AS player_id,p.name,p.position,p.headshot_url FROM roster_memberships r JOIN players p ON p.id=r.player_id WHERE r.left_on IS NULL;
CREATE OR REPLACE VIEW roster_salaries AS SELECT r.season_id,r.team_id,r.player_id,CASE WHEN COUNT(cs.contract_id)=1 THEN MAX(cs.salary) ELSE NULL END AS salary FROM active_roster r LEFT JOIN contracts c ON c.player_id=r.player_id LEFT JOIN contract_salaries cs ON cs.contract_id=c.id AND cs.season_id=r.season_id GROUP BY r.season_id,r.team_id,r.player_id;
CREATE OR REPLACE VIEW team_payroll AS SELECT t.id AS team_id,s.id AS season_id,t.name,COUNT(rs.player_id) AS roster_size,COUNT(rs.salary) AS known_salaries,COALESCE(SUM(rs.salary),0) AS known_payroll,CASE WHEN COUNT(rs.player_id)=COUNT(rs.salary) THEN s.salary_cap-SUM(COALESCE(rs.salary,0)) ELSE NULL END AS simplified_cap_space FROM teams t CROSS JOIN seasons s LEFT JOIN roster_salaries rs ON rs.team_id=t.id AND rs.season_id=s.id GROUP BY t.id,t.name,s.id,s.salary_cap;
