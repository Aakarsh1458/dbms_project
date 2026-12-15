CREATE TABLE divisions (
	name VARCHAR(20) NOT NULL,
	conference VARCHAR(8) NOT NULL,
	PRIMARY KEY (name),
	CONSTRAINT ck_division_conference CHECK (conference IN ('East','West'))
);

CREATE TABLE players (
	id BIGINT NOT NULL,
	name VARCHAR(100) NOT NULL,
	position VARCHAR(20),
	height_inches INTEGER,
	weight_lbs INTEGER,
	birth_date DATE,
	country VARCHAR(80),
	draft_year INTEGER,
	draft_round INTEGER,
	draft_number INTEGER,
	PRIMARY KEY (id)
);

CREATE INDEX ix_players_name ON players (name);

CREATE TABLE seasons (
	id INTEGER NOT NULL,
	label VARCHAR(10) NOT NULL,
	salary_cap NUMERIC(15, 2),
	luxury_tax NUMERIC(15, 2),
	first_apron NUMERIC(15, 2),
	second_apron NUMERIC(15, 2),
	roster_observed_on DATE,
	source VARCHAR(255),
	retrieved_on DATE,
	PRIMARY KEY (id),
	CONSTRAINT ck_season_cap CHECK (salary_cap >= 0),
	CONSTRAINT ck_season_thresholds CHECK (luxury_tax >= salary_cap AND first_apron >= luxury_tax AND second_apron >= first_apron),
	UNIQUE (label)
);

CREATE TABLE player_statistics (
	player_id BIGINT NOT NULL,
	season_id INTEGER NOT NULL,
	games INTEGER NOT NULL,
	points INTEGER NOT NULL,
	rebounds INTEGER NOT NULL,
	assists INTEGER NOT NULL,
	PRIMARY KEY (player_id, season_id),
	CONSTRAINT ck_stats_counts CHECK (games >= 0 AND points >= 0 AND rebounds >= 0 AND assists >= 0),
	FOREIGN KEY(player_id) REFERENCES players (id),
	FOREIGN KEY(season_id) REFERENCES seasons (id)
);

CREATE TABLE teams (
	id BIGINT NOT NULL,
	name VARCHAR(100) NOT NULL,
	abbreviation VARCHAR(4) NOT NULL,
	city VARCHAR(80) NOT NULL,
	division VARCHAR(20),
	PRIMARY KEY (id),
	UNIQUE (abbreviation),
	CONSTRAINT fk_team_division FOREIGN KEY(division) REFERENCES divisions (name)
);

CREATE TABLE trades (
	id BIGINT NOT NULL AUTO_INCREMENT,
	season_id INTEGER NOT NULL,
	created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
	executed_at TIMESTAMP NULL,
	status VARCHAR(20) NOT NULL DEFAULT 'proposed',
	PRIMARY KEY (id),
	CONSTRAINT ck_trade_status CHECK (status IN ('proposed','completed','cancelled')),
	FOREIGN KEY(season_id) REFERENCES seasons (id)
);

CREATE TABLE contracts (
	id BIGINT NOT NULL AUTO_INCREMENT,
	player_id BIGINT NOT NULL,
	signing_team_id BIGINT NOT NULL,
	start_date DATE NOT NULL,
	end_date DATE NOT NULL,
	free_agency_type VARCHAR(12),
	source VARCHAR(255) NOT NULL,
	retrieved_on DATE NOT NULL,
	PRIMARY KEY (id),
	CONSTRAINT ck_contract_dates CHECK (end_date >= start_date),
	CONSTRAINT ck_contract_fa CHECK (free_agency_type IN ('UFA','RFA')),
	CONSTRAINT uq_contract UNIQUE (player_id, signing_team_id, start_date, end_date),
	FOREIGN KEY(player_id) REFERENCES players (id),
	FOREIGN KEY(signing_team_id) REFERENCES teams (id)
);

CREATE INDEX ix_contracts_end_date ON contracts (end_date);

CREATE TABLE draft_picks (
	id BIGINT NOT NULL AUTO_INCREMENT,
	draft_year INTEGER NOT NULL,
	round_no INTEGER NOT NULL CONSTRAINT ck_pick_round CHECK (round_no IN (1,2)),
	original_team_id BIGINT NOT NULL,
	current_team_id BIGINT NOT NULL,
	source VARCHAR(255) NOT NULL,
	retrieved_on DATE NOT NULL,
	PRIMARY KEY (id),
	CONSTRAINT uq_original_pick UNIQUE (draft_year, round_no, original_team_id),
	FOREIGN KEY(original_team_id) REFERENCES teams (id),
	FOREIGN KEY(current_team_id) REFERENCES teams (id)
);

CREATE TABLE roster_memberships (
	id BIGINT NOT NULL AUTO_INCREMENT,
	player_id BIGINT NOT NULL,
	team_id BIGINT NOT NULL,
	season_id INTEGER NOT NULL,
	joined_on DATE NOT NULL,
	left_on DATE,
	jersey VARCHAR(5),
	active_player BIGINT GENERATED ALWAYS AS (CASE WHEN left_on IS NULL THEN player_id ELSE NULL END) STORED,
	PRIMARY KEY (id),
	CONSTRAINT uq_roster_active UNIQUE (active_player, season_id),
	CONSTRAINT ck_roster_dates CHECK (left_on IS NULL OR left_on >= joined_on),
	FOREIGN KEY(player_id) REFERENCES players (id),
	FOREIGN KEY(team_id) REFERENCES teams (id),
	FOREIGN KEY(season_id) REFERENCES seasons (id)
);

CREATE INDEX ix_roster_team_season ON roster_memberships (team_id, season_id, left_on);

CREATE TABLE simulated_roster (
	player_id BIGINT NOT NULL,
	season_id INTEGER NOT NULL,
	team_id BIGINT NOT NULL,
	trade_id BIGINT NOT NULL,
	PRIMARY KEY (player_id, season_id),
	FOREIGN KEY(player_id) REFERENCES players (id),
	FOREIGN KEY(season_id) REFERENCES seasons (id),
	FOREIGN KEY(team_id) REFERENCES teams (id),
	FOREIGN KEY(trade_id) REFERENCES trades (id)
);

CREATE TABLE trade_teams (
	trade_id BIGINT NOT NULL,
	team_id BIGINT NOT NULL,
	PRIMARY KEY (trade_id, team_id),
	FOREIGN KEY(trade_id) REFERENCES trades (id),
	FOREIGN KEY(team_id) REFERENCES teams (id)
);

CREATE TABLE contract_salaries (
	contract_id BIGINT NOT NULL,
	season_id INTEGER NOT NULL,
	salary NUMERIC(15, 2) NOT NULL CONSTRAINT ck_salary_amount CHECK (salary >= 0),
	PRIMARY KEY (contract_id, season_id),
	FOREIGN KEY(contract_id) REFERENCES contracts (id) ON DELETE CASCADE,
	FOREIGN KEY(season_id) REFERENCES seasons (id)
);

CREATE TABLE simulated_picks (
	pick_id BIGINT NOT NULL,
	team_id BIGINT NOT NULL,
	trade_id BIGINT NOT NULL,
	PRIMARY KEY (pick_id),
	FOREIGN KEY(pick_id) REFERENCES draft_picks (id),
	FOREIGN KEY(team_id) REFERENCES teams (id),
	FOREIGN KEY(trade_id) REFERENCES trades (id)
);

CREATE TABLE trade_picks (
	trade_id BIGINT NOT NULL,
	pick_id BIGINT NOT NULL,
	from_team_id BIGINT NOT NULL,
	to_team_id BIGINT NOT NULL,
	PRIMARY KEY (trade_id, pick_id),
	FOREIGN KEY(trade_id, from_team_id) REFERENCES trade_teams (trade_id, team_id),
	FOREIGN KEY(trade_id, to_team_id) REFERENCES trade_teams (trade_id, team_id),
	CONSTRAINT ck_pick_trade_teams CHECK (from_team_id <> to_team_id),
	FOREIGN KEY(pick_id) REFERENCES draft_picks (id)
);

CREATE TABLE trade_players (
	trade_id BIGINT NOT NULL,
	player_id BIGINT NOT NULL,
	from_team_id BIGINT NOT NULL,
	to_team_id BIGINT NOT NULL,
	PRIMARY KEY (trade_id, player_id),
	FOREIGN KEY(trade_id, from_team_id) REFERENCES trade_teams (trade_id, team_id),
	FOREIGN KEY(trade_id, to_team_id) REFERENCES trade_teams (trade_id, team_id),
	CONSTRAINT ck_player_trade_teams CHECK (from_team_id <> to_team_id),
	FOREIGN KEY(player_id) REFERENCES players (id)
);
