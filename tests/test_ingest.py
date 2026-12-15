from scripts import import_nba


def test_retry_and_cache_replay(monkeypatch, tmp_path):
    monkeypatch.setattr(import_nba, "RAW", tmp_path)
    waits = []
    monkeypatch.setattr(import_nba.time, "sleep", waits.append)
    attempts = []

    class Endpoint:
        def get_normalized_dict(self):
            return {"CommonTeamRoster": [{"PLAYER_ID": 990000001, "PLAYER": "Synthetic Guard"}]}

    def request():
        attempts.append(True)
        if len(attempts) < 3:
            raise TimeoutError("Synthetic upstream timeout")
        return Endpoint()

    first = import_nba.fetch(request, "CommonTeamRoster", "synthetic.json", use_cache=False)
    cached = import_nba.fetch(request, "CommonTeamRoster", "synthetic.json", use_cache=True)
    assert first == cached
    assert len(attempts) == 3
    assert waits == [2, 4, 0.8]
