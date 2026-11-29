"""Resolve human location filters against the currently deployed /v2/catalog."""
import json
import math
import re
import urllib.request

def load_catalog(base_url='http://10.10.49.47:10765'):
    http=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with http.open(base_url.rstrip('/')+'/v2/catalog',timeout=30) as response:
        catalog=json.load(response)
    ids=[t['target_id'] for t in catalog['targets']]
    if len(ids)!=len(set(ids)):raise ValueError('服务目录包含重复target_id')
    return catalog

def tuyere_numbers(target):
    return sorted({int(v) for s in target['sensor_ids'] for v in re.findall(r'\((\d+)#风口\)',s)})

def find_targets(catalog,*,elevation_m=None,tuyere=None,point_id=None,sensor_id=None,target_kind=None):
    """All matches; wind labels are name hints, not confirmed physical angles."""
    result=[]
    for target in catalog['targets']:
        if elevation_m is not None and (target.get('elevation_m') is None or not math.isclose(float(target['elevation_m']),float(elevation_m),abs_tol=1e-6,rel_tol=0)):continue
        if tuyere is not None and int(tuyere) not in tuyere_numbers(target):continue
        if point_id is not None and point_id not in target['point_ids']:continue
        if sensor_id is not None and sensor_id not in target['sensor_ids']:continue
        if target_kind is not None and target_kind!=target['target_kind']:continue
        result.append(target)
    return result
#查找函数
def resolve_target_id(catalog,**filters):
    """Require a unique match; never silently pick the first ambiguous target."""
    matches=find_targets(catalog,**filters)
    if len(matches)!=1:
        raise ValueError(f'匹配到{len(matches)}个目标，请增加测点编号或完整点名条件：'+str([t['target_id'] for t in matches]))
    return matches[0]['target_id']

def target_label(target):
    winds=tuyere_numbers(target)
    elevation=target.get('elevation_m')
    level=f'{elevation:.3f}米' if elevation is not None else '标高未登记'
    direction='/'.join(map(str,winds))+'#风口' if winds else '、'.join(target['point_ids'])
    return level+' / '+direction

def select_locations(catalog,locations,*,all_targets=False):
    """Resolve every requested location before any calculation is submitted."""
    if not isinstance(all_targets,bool):raise ValueError('ALL_TARGETS必须为True或False')
    if all_targets:return [t['target_id'] for t in catalog['targets']],list(catalog['targets'])
    if not isinstance(locations,list) or not locations:raise ValueError('请在LOCATIONS填写至少一处标高和风口；全点计算请显式设置ALL_TARGETS=True')
    selected=[];seen=set()
    for location in locations:
        if not isinstance(location,dict) or 'elevation_m' not in location or 'tuyere' not in location:
            raise ValueError('每处位置须填写elevation_m和tuyere')
        if location['elevation_m'] is None or location['tuyere'] is None:
            raise ValueError('标高和风口不能留空')
        gid=resolve_target_id(catalog,**location)
        if gid not in seen:
            selected.append(next(t for t in catalog['targets'] if t['target_id']==gid));seen.add(gid)
    return [t['target_id'] for t in selected],selected

def selection_rows(targets):
    return [{'位置':target_label(t),'target_id':t['target_id'],'包含测点':t['point_ids'],
             '完整点名':t['sensor_ids'],'残厚能力':t['capabilities']['thickness']} for t in targets]

if __name__=='__main__':
    catalog=load_catalog()
    target_id=resolve_target_id(catalog,elevation_m=10.690,tuyere=4)
    print(json.dumps({'target_ids':[target_id],'target':find_targets(catalog,point_id='P0070')[0]},ensure_ascii=False,indent=2))
