"""Resume the same task once its existing remote jobs complete."""
import json
import sqlite3
import time
from pathlib import Path
import sys
import httpx

ROOT=Path(__file__).resolve().parents[1]
tid=sys.argv[1]
last=None
while True:
    with sqlite3.connect('file:'+str(ROOT/'var/tasks.sqlite3')+'?mode=ro',uri=True) as c:
        row=c.execute('SELECT state,payload FROM tasks WHERE id=?',(tid,)).fetchone()
        if not row:raise SystemExit('Task missing')
        state,payload=row[0],json.loads(row[1])
        jobs=[(a,json.loads(b)) for a,b in c.execute('SELECT algorithm,body FROM runtime_jobs WHERE task_id=?',(tid,))]
    if state=='cancelled':raise SystemExit('Task cancelled')
    if state=='partial' and payload.get('stage')=='available_results_report':
        cfg=json.loads((ROOT/'var/dual-layer-client.json').read_text(encoding='utf-8-sig'))
        try:
            pending=[]
            with httpx.Client(timeout=20,trust_env=False) as client:
                for algorithm,job in jobs:
                    if job.get('status') not in ('queued','running','submitted'):continue
                    role=algorithm.split(':')[-2];port={'anomaly':9765,'thickness':10765,'attribution':8765}[role]
                    url=job.get('accepted',{}).get('status_url')
                    if not url:pending.append(algorithm);continue
                    if not url.startswith('http'):url=f'http://10.10.49.47:{port}'+url
                    response=client.get(url);response.raise_for_status()
                    if response.json().get('status') in ('queued','running','submitted'):pending.append(algorithm)
                if not pending:
                    response=client.post(cfg['service_url'].rstrip('/')+'/analysis/tasks/'+tid+'/resume',
                        headers={'Authorization':'Bearer '+cfg['token']})
                    response.raise_for_status();print('RESUMED '+tid,flush=True);break
            marker=tuple(pending)
            if marker!=last:print('WAITING '+json.dumps(pending),flush=True);last=marker
        except httpx.HTTPError as exc:print('RETRY '+type(exc).__name__,flush=True)
    time.sleep(30)
