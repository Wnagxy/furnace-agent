"""Resume named existing reports in order; credentials are never printed."""
import argparse
import json
import time
from pathlib import Path
import httpx

ROOT=Path(__file__).resolve().parents[1]


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('task_ids',nargs='+')
    args=parser.parse_args()
    for tid in args.task_ids:
        last=None
        while True:
            credentials=json.loads((ROOT/'var/dual-layer-client.json').read_text(encoding='utf-8-sig'))
            try:
                with httpx.Client(timeout=60,trust_env=False,
                    headers={'Authorization':'Bearer '+credentials['token']}) as client:
                    base=credentials['service_url'].rstrip('/')+'/analysis/tasks/'+tid
                    response=client.get(base);response.raise_for_status();task=response.json()
                    state=task['state'];presentation=task.get('presentation') or {}
                    marker=(state,task.get('stage'),presentation.get('narrative_status'))
                    if marker!=last:
                        print(json.dumps({'task_id':tid,'state':state,'stage':task.get('stage'),
                            'narrative':presentation.get('narrative_status')},ensure_ascii=False),flush=True)
                        last=marker
                    if state in ('completed','partial') and presentation.get('answer_origin')=='model':
                        print('REPORT_READY '+tid,flush=True)
                        break
                    if state in ('partial','failed') and not task.get('resume_execution'):
                        response=client.post(base+'/resume');response.raise_for_status()
                    elif state in ('failed','cancelled','needs_input','partial'):
                        raise RuntimeError('Report did not complete: '+tid+' '+state)
            except (httpx.TransportError,httpx.HTTPStatusError) as exc:
                print('STATUS_RETRY '+tid+' '+type(exc).__name__,flush=True)
            time.sleep(15)


if __name__=='__main__':main()
