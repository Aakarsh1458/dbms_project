import argparse, time
from datetime import date
from sqlalchemy import text
from app.db import engine

def run(season, snapshot_date):
    from nba_api.stats.static import teams
    from nba_api.stats.endpoints import commonteamroster
    year=int(season[:4]); records=[]
    # Fetch every roster before any writes; a partial upstream response cannot erase data.
    for team in teams.get_teams():
        for attempt in range(3):
            try:
                roster=commonteamroster.CommonTeamRoster(team_id=team['id'],season=season,timeout=40).get_data_frames()[0]
                if roster.empty: raise ValueError('Empty roster')
                records.append((team,roster.to_dict('records'))); break
            except Exception:
                if attempt==2: raise
                time.sleep(2**attempt)
        time.sleep(0.8)
    seen=set()
    for team, roster in records:
        for p in roster:
            pid=int(p['PLAYER_ID'])
            if pid in seen: raise ValueError(f'Duplicate player {pid}; review upstream snapshot')
            seen.add(pid)
    with engine().begin() as c:
        c.execute(text('INSERT IGNORE INTO seasons(id,label) VALUES(:id,:label)'),dict(id=year,label=season))
        if c.execute(text('SELECT COUNT(*) FROM roster_memberships WHERE season_id=:s'),dict(s=year)).scalar():
            raise ValueError('Season already has memberships; refusing to overwrite simulation/history')
        for t, roster in records:
            c.execute(text('INSERT INTO teams(id,name,abbreviation,city,logo_url) VALUES(:id,:full_name,:abbreviation,:city,:logo) ON DUPLICATE KEY UPDATE name=VALUES(name),city=VALUES(city),logo_url=VALUES(logo_url)'),{**t,'logo':f"https://cdn.nba.com/logos/nba/{t['id']}/global/L/logo.svg"})
            for p in roster:
                pid=int(p['PLAYER_ID'])
                c.execute(text('INSERT INTO players(id,name,position,headshot_url) VALUES(:id,:name,:pos,:img) ON DUPLICATE KEY UPDATE name=VALUES(name),position=VALUES(position)'),dict(id=pid,name=p['PLAYER'],pos=p.get('POSITION') or None,img=f'https://cdn.nba.com/headshots/nba/latest/1040x760/{pid}.png'))
                c.execute(text('INSERT INTO roster_memberships(player_id,team_id,season_id,joined_on) VALUES(:p,:t,:s,:d)'),dict(p=pid,t=t['id'],s=year,d=snapshot_date))
    print(f'Imported {len(records)} teams and {len(seen)} players')
if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--season',required=True); parser.add_argument('--snapshot-date',type=date.fromisoformat,default=date.today()); a=parser.parse_args(); run(a.season,a.snapshot_date)
