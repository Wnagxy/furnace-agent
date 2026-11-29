"""Runnable helpers used verbatim by the reason-one integration workbook."""
from pathlib import Path
import hashlib
import importlib.util
import json
import time
import uuid
import urllib.request

import numpy as np
import pandas as pd
from .target_lookup import resolve_target_id

BASES = {'anomaly':'http://10.10.49.47:9765',
         'thickness':'http://10.10.49.47:10765',
         'attribution':'http://10.10.49.47:8765'}
HTTP = urllib.request.build_opener(urllib.request.ProxyHandler({}))


class DataAccess:
    def __init__(self, data, start, end):
        self.data = Path(data).resolve()
        self.start, self.end = start, end
        self.catalog = json.loads((self.data/'catalog.json').read_text(encoding='utf8'))
        self.items = {d['dataset_id']:d for d in self.catalog['datasets']}
        spec = importlib.util.spec_from_file_location('reason1_query_data', self.data/'query_data.py')
        self.query = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.query)

    def get(self, dataset_id, cols=None, dated=True):
        return self.query.read_dataset(dataset_id, columns=cols,
            start=self.start if dated else None, end=self.end if dated else None,
            limit=None).to_pandas()

    def read_json(self, dataset_id):
        return json.loads((self.data/self.items[dataset_id]['path']).read_text(encoding='utf8'))

    def sidewall_temperature(self, target, *, allow_proxy=False):
        """Return measured T1/T2/Tw and raw gradient, without filling missing hours."""
        defaults = target.get('parameter_defaults', {})
        shallow, deep = defaults.get('source_shallow_sensor'), defaults.get('source_deep_sensor')
        if not shallow or not deep:
            raise ValueError('此目标无已登记浅/深电偶对；单测点温度请按M01读取')
        mapping = self.read_json('wall_temperature_mapping')['groups'][target['target_id']]
        status = mapping['status']
        sources = mapping.get('sources', [])
        direct = status == 'same_elevation_same_tuyere'
        if status == 'unresolved' or not sources:
            raise ValueError('对应壁温尚未解决；请用M01读取已有电偶温度，不用常数补壁温')
        if not direct and not allow_proxy:
            raise ValueError('该壁温为代理，需显式allow_proxy=True并保留对应状态')
        if len(sources) != 1 or sources[0].get('weight', 1) != 1:
            raise ValueError('本示例只接受当前登记的单通道壁温，不自动求平均')
        wall = sources[0]['sensor_id']
        temp = self.get('temperature_long', ['time','sensor_id','value'])
        selected = temp[temp.sensor_id.isin([shallow,deep,wall])]
        if selected.duplicated(['time','sensor_id']).any():
            raise ValueError('同一时间/测点存在重复记录，请先核查')
        wide = selected.pivot(index='time', columns='sensor_id', values='value')
        expected = pd.date_range(self.start, self.end, freq='h', inclusive='left')
        if expected.tz is not None:
            expected = expected.tz_convert('Asia/Shanghai').tz_localize(None)
        wide = wide.reindex(index=expected, columns=[shallow,deep,wall])
        wide.columns = ['T1_c','T2_c','wall_temperature_c']
        spacing = defaults['sensor_spacing_m']
        wide['gradient_c_per_m'] = (wide.T2_c-wide.T1_c)/spacing
        wide['target_id'] = target['target_id']
        wide['wall_sensor_id'] = wall
        wide['wall_mapping_status'] = status
        wide['wall_physical_installation_confirmed'] = mapping['physical_installation_confirmed']
        wide['tw_boundary_equivalence_confirmed'] = mapping['tw_boundary_equivalence_confirmed']
        wide['input_complete'] = np.isfinite(wide[['T1_c','T2_c','wall_temperature_c']]).all(axis=1)
        wide.index.name = 'time'
        return wide.reset_index()


def call(role, path, body=None):
    req = urllib.request.Request(BASES[role]+path,
        data=None if body is None else json.dumps(body).encode('utf8'),
        headers={'Content-Type':'application/json'})
    with HTTP.open(req, timeout=60) as response:
        return json.load(response)


def service_configs(data):
    configs = {role:call(role, '/v2/config') for role in BASES}
    digest = hashlib.sha256((Path(data)/'catalog.json').read_bytes()).hexdigest()
    if {c['data_catalog_sha256'] for c in configs.values()} != {digest}:
        raise ValueError('当前在线数据包与本地不同，请先同步新版数据和说明后再计算')
    if len({c['topology']['profile_sha256'] for c in configs.values()}) != 1:
        raise ValueError('三个服务参数来源摘要不一致，不能混用结果')
    return configs


def submit_and_download(role, payload, folder, timeout_seconds=1800):
    folder = Path(folder).resolve()
    folder.mkdir(parents=True, exist_ok=True)
    payload = {'contract_version':'hearth-agent-v1', 'request_id':'reason1-'+uuid.uuid4().hex,
        'algorithm':role, 'furnace_id':'BF1', 'profile':'all_points_v1', **payload}
    accepted = call(role, '/v2/jobs', payload)
    (folder/'request.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf8')
    (folder/'accepted.json').write_text(json.dumps(accepted,ensure_ascii=False,indent=2),encoding='utf8')
    deadline = time.monotonic()+timeout_seconds
    while True:
        state = call(role, accepted['status_url'])
        if state['status'] not in ('queued','running'):
            break
        if time.monotonic() >= deadline:
            raise TimeoutError('作业仍在服务端运行；按accepted.json中的status_url继续查询')
        time.sleep(2)
    (folder/'job.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
    if state['status'] != 'completed':
        raise RuntimeError(state)
    result = call(role, accepted['result_url'])
    (folder/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    for key, meta in result['artifacts'].items():
        dest = (folder/meta['path']).resolve()
        if not dest.is_relative_to(folder):
            raise ValueError('结果文件路径越界')
        dest.parent.mkdir(parents=True,exist_ok=True)
        with HTTP.open(BASES[role]+state['artifact_urls'][key],timeout=60) as response:
            dest.write_bytes(response.read())
    return state, result


def read_artifact(result, folder, key):
    meta = result['artifacts'][key]
    path = Path(folder)/meta['path']
    if meta['format'] == 'parquet':
        return pd.read_parquet(path)
    return json.loads(path.read_text(encoding='utf8'))
