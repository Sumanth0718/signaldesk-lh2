"""Skip heavyweight browser and model downloads when the Sheet already matches."""
import json
import os
import sqlite3
import time
from pathlib import Path
from agent import domain, read, sheets

def pending(rows,path):
    if not Path(path).exists():
        return True
    with sqlite3.connect(path) as db:
        cached={key:(when,json.loads(record)) for key,when,record in db.execute('SELECT domain,checked,record FROM companies')}
    for row in rows:
        if len(row)<2:
            continue
        try:
            d=domain(row[1])
        except ValueError:
            continue
        if d not in cached:
            return True
        when,v=cached[d]
        ttl=600 if v['model']=='Deferred' else 86400
        if time.time()-when>=ttl or v.get('version')!=2 or len(row)<8 or row[7]!=v['checked']:
            return True
    return False

if __name__=='__main__':
    should_run=os.getenv('EVENT')!='schedule' or pending(read(sheets()),'state/companies.db')
    with open(os.environ['GITHUB_OUTPUT'],'a') as f:
        print('run='+str(should_run).lower(),file=f)
