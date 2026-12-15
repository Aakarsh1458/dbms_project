CREATE OR REPLACE VIEW team_profiles AS
SELECT t.*, d.conference
FROM teams t LEFT JOIN divisions d ON d.name = t.division;
