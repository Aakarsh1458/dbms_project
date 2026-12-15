import os
from datetime import date
from decimal import Decimal
from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from app.db import db
app=FastAPI(title='NBA Front Office',version='0.1.0')
app.add_middleware(CORSMiddleware,allow_origins=os.getenv('CORS_ORIGINS','http://localhost:5173').split(','),allow_methods=['*'],allow_headers=['*'])
def rows(s,q,**p): return [dict(r) for r in s.execute(text(q),p).mappings()]
def one(s,q,**p):
    r=rows(s,q,**p)
    if not r: raise HTTPException(404,'Record not found')
    return r[0]
@app.get('/health')
def health(): return {'status':'ok'}
@app.get('/api/v1/teams')
def teams(s=Depends(db)): return rows(s,'SELECT * FROM teams ORDER BY name')
@app.get('/api/v1/seasons')
def seasons(s=Depends(db)): return rows(s,'SELECT * FROM seasons ORDER BY id DESC')
@app.get('/api/v1/teams/{team_id}/roster')
def roster(team_id:int,season:int,s=Depends(db)): return rows(s,'SELECT a.*,rs.salary FROM active_roster a JOIN roster_salaries rs USING(season_id,team_id,player_id) WHERE a.team_id=:t AND a.season_id=:y ORDER BY a.name',t=team_id,y=season)
@app.get('/api/v1/players')
def players(search:str='',limit:int=Query(50,ge=1,le=200),offset:int=Query(0,ge=0),s=Depends(db)): return rows(s,'SELECT * FROM players WHERE name LIKE :q ORDER BY name,id LIMIT :l OFFSET :o',q='%'+search+'%',l=limit,o=offset)
@app.get('/api/v1/players/{player_id}')
def player(player_id:int,s=Depends(db)):
    p=one(s,'SELECT * FROM players WHERE id=:p',p=player_id)
    p['memberships']=rows(s,'SELECT r.*,t.name AS team_name FROM roster_memberships r JOIN teams t ON t.id=r.team_id WHERE r.player_id=:p ORDER BY joined_on DESC',p=player_id)
    p['contracts']=rows(s,'SELECT c.*,cs.season_id,cs.salary FROM contracts c LEFT JOIN contract_salaries cs ON cs.contract_id=c.id WHERE c.player_id=:p',p=player_id); return p
class PlayerIn(BaseModel):
    id:int=Field(gt=0); name:str=Field(min_length=1,max_length=100); position:str|None=Field(default=None,max_length=20)
@app.post('/api/v1/players',status_code=201)
def create_player(p:PlayerIn,s=Depends(db)):
    try:
        s.execute(text('INSERT INTO players(id,name,position,headshot_url) VALUES(:id,:name,:position,:img)'),{**p.model_dump(),'img':f'https://cdn.nba.com/headshots/nba/latest/1040x760/{p.id}.png'}); s.commit()
    except IntegrityError: s.rollback(); raise HTTPException(409,'Duplicate player')
    return {'id':p.id}
class PlayerUpdate(BaseModel):
    name:str=Field(min_length=1,max_length=100); position:str|None=Field(default=None,max_length=20)
@app.put('/api/v1/players/{player_id}')
def update_player(player_id:int,p:PlayerUpdate,s=Depends(db)):
    one(s,'SELECT id FROM players WHERE id=:id',id=player_id); s.execute(text('UPDATE players SET name=:name,position=:position WHERE id=:id'),{**p.model_dump(),'id':player_id}); s.commit(); return {'id':player_id}
@app.delete('/api/v1/players/{player_id}')
def delete_player(player_id:int,s=Depends(db)):
    try:
        result=s.execute(text('DELETE FROM players WHERE id=:id'),dict(id=player_id))
        if not result.rowcount: raise HTTPException(404,'Record not found')
        s.commit()
    except IntegrityError: s.rollback(); raise HTTPException(409,'Player has dependent records')
    return {'deleted':player_id}
@app.get('/api/v1/reports/payroll')
def payroll(season:int,s=Depends(db)): return rows(s,'SELECT * FROM team_payroll WHERE season_id=:y ORDER BY known_payroll DESC',y=season)
@app.get('/api/v1/reports/positions')
def positions(season:int,s=Depends(db)): return rows(s,'SELECT t.name,a.position,COUNT(*) AS player_count FROM active_roster a JOIN teams t ON t.id=a.team_id WHERE a.season_id=:y GROUP BY t.id,t.name,a.position',y=season)
@app.get('/api/v1/reports/salaries')
def salaries(season:int,s=Depends(db)): return one(s,'SELECT COUNT(salary) AS known_count, SUM(salary) AS total, AVG(salary) AS average, MIN(salary) AS minimum, MAX(salary) AS maximum FROM roster_salaries WHERE season_id=:y',y=season)
@app.get('/api/v1/reports/above-average')
def above_average(season:int,s=Depends(db)): return rows(s,'SELECT p.name,r.salary FROM roster_salaries r JOIN players p ON p.id=r.player_id WHERE r.season_id=:y AND r.salary>(SELECT AVG(salary) FROM roster_salaries WHERE season_id=:y) ORDER BY r.salary DESC',y=season)
@app.get('/api/v1/draft-picks')
def picks(team_id:int|None=None,s=Depends(db)): return rows(s,'SELECT * FROM draft_picks WHERE (:t IS NULL OR current_team_id=:t) ORDER BY draft_year,round_no',t=team_id)
@app.get('/api/v1/trades')
def trades(s=Depends(db)): return rows(s,'SELECT * FROM trades ORDER BY id DESC')
class Move(BaseModel):
    asset_id:int=Field(gt=0); from_team_id:int=Field(gt=0); to_team_id:int=Field(gt=0)
class TradeIn(BaseModel):
    season_id:int; players:list[Move]=Field(default_factory=list,max_length=30); picks:list[Move]=Field(default_factory=list,max_length=30)

def validate_trade(s,p,lock=False):
    moves=p.players+p.picks
    if not moves: raise HTTPException(422,'Select at least one asset')
    if any(m.from_team_id==m.to_team_id for m in moves): raise HTTPException(422,'Teams must differ')
    for group in (p.players,p.picks):
        if len({m.asset_id for m in group})!=len(group): raise HTTPException(422,'Duplicate assets')
    ids=sorted({i for m in moves for i in (m.from_team_id,m.to_team_id)})
    suffix=' FOR UPDATE' if lock else ''
    one(s,'SELECT id FROM seasons WHERE id=:y',y=p.season_id)
    for i in ids: one(s,'SELECT id FROM teams WHERE id=:i'+suffix,i=i)
    delta={i:Decimal(0) for i in ids}; missing=[]
    for m in sorted(p.players,key=lambda m:m.asset_id):
        r=one(s,'SELECT id,team_id FROM roster_memberships WHERE player_id=:a AND season_id=:y AND left_on IS NULL'+suffix,a=m.asset_id,y=p.season_id)
        if r['team_id']!=m.from_team_id: raise HTTPException(409,'Player ownership changed')
        salary=one(s,'SELECT salary FROM roster_salaries WHERE player_id=:a AND season_id=:y',a=m.asset_id,y=p.season_id)['salary']
        if salary is None: missing.append(m.asset_id)
        else: delta[m.from_team_id]-=salary; delta[m.to_team_id]+=salary
    for m in sorted(p.picks,key=lambda m:m.asset_id):
        r=one(s,'SELECT current_team_id FROM draft_picks WHERE id=:a'+suffix,a=m.asset_id)
        if r['current_team_id']!=m.from_team_id: raise HTTPException(409,'Pick ownership changed')
    return {'ownership_valid':True,'salary_data_complete':not missing,'missing_salary_player_ids':missing,'known_salary_delta':delta,'note':'Simulation only; NBA CBA legality not evaluated.'},ids
@app.post('/api/v1/trades/preview')
def preview(p:TradeIn,s=Depends(db)): return validate_trade(s,p)[0]
@app.post('/api/v1/trades/execute',status_code=201)
def execute(p:TradeIn,s=Depends(db)):
    try:
        with s.begin():
            result,ids=validate_trade(s,p,True)
            tid=s.execute(text("INSERT INTO trades(season_id,status) VALUES(:y,'completed')"),dict(y=p.season_id)).lastrowid
            for i in ids: s.execute(text('INSERT INTO trade_teams VALUES(:t,:i)'),dict(t=tid,i=i))
            for m in p.players:
                params=dict(t=tid,a=m.asset_id,f=m.from_team_id,r=m.to_team_id,y=p.season_id,d=date.today())
                s.execute(text('UPDATE roster_memberships SET left_on=:d WHERE player_id=:a AND season_id=:y AND left_on IS NULL'),params)
                s.execute(text('INSERT INTO roster_memberships(player_id,team_id,season_id,joined_on) VALUES(:a,:r,:y,:d)'),params)
                s.execute(text('INSERT INTO trade_players VALUES(:t,:a,:f,:r)'),params)
            for m in p.picks:
                params=dict(t=tid,a=m.asset_id,f=m.from_team_id,r=m.to_team_id)
                s.execute(text('UPDATE draft_picks SET current_team_id=:r WHERE id=:a'),params)
                s.execute(text('INSERT INTO trade_picks VALUES(:t,:a,:f,:r)'),params)
        return {'trade_id':tid,**result}
    except IntegrityError: raise HTTPException(409,'Trade conflicts with database constraints')
