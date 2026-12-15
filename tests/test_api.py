from fastapi.testclient import TestClient
from app.main import app
from app.db import db
app.dependency_overrides[db]=lambda: None
client=TestClient(app)
def test_health(): assert client.get('/health').json()=={'status':'ok'}
def test_openapi(): assert '/api/v1/trades/execute' in client.get('/openapi.json').json()['paths']
def test_invalid_move(): assert client.post('/api/v1/trades/preview',json={'season_id':2026,'players':[{'asset_id':0,'from_team_id':1,'to_team_id':2}]}).status_code==422
