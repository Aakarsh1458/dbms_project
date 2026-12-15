import argparse,csv
from sqlalchemy import text
from app.db import engine
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('csv'); a=p.parse_args()
    with open(a.csv,encoding='utf-8-sig',newline='') as f, engine().begin() as c:
        for r in csv.DictReader(f):
            c.execute(text('INSERT INTO draft_picks(draft_year,round_no,original_team_id,current_team_id) VALUES(:draft_year,:round_no,:original_team_id,:current_team_id)'),{k:int(r[k]) for k in ('draft_year','round_no','original_team_id','current_team_id')})
