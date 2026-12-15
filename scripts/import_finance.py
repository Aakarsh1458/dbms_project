"""Import verified contract rows; one CSV row per player/contract/season."""
import argparse,csv
from decimal import Decimal
from datetime import date
from sqlalchemy import text
from app.db import engine

def run(path):
    with open(path,encoding='utf-8-sig',newline='') as f: records=list(csv.DictReader(f))
    with engine().begin() as c:
        for r in records:
            p,t,y=int(r['player_id']),int(r['signing_team_id']),int(r['season_id']); start,end=date.fromisoformat(r['start_date']),date.fromisoformat(r['end_date']); salary=Decimal(r['salary']); source=r['source'].strip()
            if not source or salary<0 or end<start: raise ValueError('Invalid contract row')
            c.execute(text('INSERT IGNORE INTO seasons(id,label) VALUES(:y,:label)'),dict(y=y,label=f'{y}-{(y+1)%100:02d}'))
            existing=c.execute(text('SELECT id FROM contracts WHERE player_id=:p AND signing_team_id=:t AND start_date=:start AND end_date=:end'),dict(p=p,t=t,start=start,end=end)).scalars().all()
            if len(existing)>1: raise ValueError('Duplicate contracts')
            cid=existing[0] if existing else c.execute(text('INSERT INTO contracts(player_id,signing_team_id,start_date,end_date,source) VALUES(:p,:t,:start,:end,:source)'),dict(p=p,t=t,start=start,end=end,source=source)).lastrowid
            c.execute(text('INSERT INTO contract_salaries(contract_id,season_id,salary) VALUES(:c,:y,:s) ON DUPLICATE KEY UPDATE salary=VALUES(salary)'),dict(c=cid,y=y,s=salary))
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('csv'); run(p.parse_args().csv)
