"""Bounded M02, M05a and M07 adapters over the unchanged delivery reader."""
import json
import pandas as pd
from .delivery.reason1_access import DataAccess

OPERATION_METRICS = {
    "blast_volume": ["风量"], "blast_pressure": ["风压"],
    "hot_blast_temperature": ["风温"], "oxygen_enrichment_pct": ["富氧率"],
    "utilization_coefficient": ["利用系数"], "permeability_index": ["透气性指数"],
    "blast_kinetic_energy": ["鼓风动能", "动能"],
    "actual_production_t": ["实际产铁量", "实际产量", "产铁量"],
    "production": ["理论产量", "理论产铁量"],
}


def operation_fields(text):
    found = [key for key, words in OPERATION_METRICS.items() if any(w in text for w in words)]
    if "理论产铁量" in text and not any(w in text for w in ["实际", "实际产铁量"]):
        found = [key for key in found if key != "actual_production_t"]
    if "工况" in text: found = list(OPERATION_METRICS)
    if "产量" in text and not any(k in found for k in ["production", "actual_production_t"]):
        found.extend(["actual_production_t", "production"])
    return list(dict.fromkeys(found))


def frame_result(frame, source, window, offset=0, limit=200, **metadata):
    frame = frame.copy()
    for column in frame.columns:
        if pd.api.types.is_datetime64_any_dtype(frame[column]):
            values = frame[column]
            values = values.dt.tz_localize("Asia/Shanghai") if values.dt.tz is None else values.dt.tz_convert("Asia/Shanghai")
            frame[column] = values.map(lambda x: x.isoformat() if pd.notna(x) else None)
    # pandas handles nonfinite values without inventing measurements.
    return {"rows": json.loads(frame.iloc[offset:offset+limit].to_json(orient="records", date_format="iso", force_ascii=False)),
            "columns": list(frame.columns), "total_rows": len(frame),
            "next_offset": offset+limit if offset+limit < len(frame) else None,
            "source_ref": source, "time_range": window, **metadata}


def operations(source, resolved, offset=0, limit=200):
    fields = resolved["operation_metrics"]
    if not fields or set(fields)-OPERATION_METRICS.keys(): raise ValueError("未登记的工况指标")
    window = resolved["time_range"]
    access = DataAccess(source.data, window["start"], window["end"])
    cols = ["date", *fields, "available_at", "production_definition", "hourly_aggregation"]
    frame = access.get("factors_daily", cols).sort_values("date")
    dictionary = json.loads((source.data/"fields.json").read_text(encoding="utf-8"))
    field_info = [f for f in dictionary if f["dataset_id"]=="factors_daily" and f["field"] in fields]
    return frame_result(frame, "adapters/factors_daily.parquet", window, offset, limit,
                        unit="见字段定义，未登记单位不推定", field_definitions=field_info,
                        scope="furnace", granularity="daily", dataset_id="factors_daily",
                        missing_counts={f:int(frame[f].isna().sum()) for f in fields},
                        note="整炉日数据；实际产量与理论产量分别展示，空值不互相补齐。")


def local_metric(source, resolved, metric):
    window = resolved.get("algorithm_time_range") or resolved["time_range"]
    access = DataAccess(source.data, window["start"], window["end"])
    if metric == "sidewall":
        frame = access.sidewall_temperature(resolved["target"], allow_proxy=True)
        return frame_result(frame, "M05a: DataAccess.sidewall_temperature", window, limit=len(frame),
                            metric=metric, unit="温度℃；梯度℃/m", target_id=resolved["target_id"],
                            note="原始电偶梯度；壁温代理状态逐行保留；不是清洗后数据或残厚模型热流。")
    if metric != "d4": raise ValueError("未知本地计算")
    points = access.get("circulation_d4_candidates", dated=False)
    if resolved.get("requested_elevation_m") is not None and not (points.elevation_m == float(resolved["requested_elevation_m"])).all():
        raise ValueError("D4仅有7.790m候选组，不能用于指定的其他标高")
    if resolved.get("requested_tuyere") is not None:
        raise ValueError("D4为炉芯与B圈候选组指数，不是单风口指标")
    temp = access.get("temperature_long")
    aligned = temp[temp.category.eq("refractory")].merge(points[["sensor_id","role","mapping_confirmed"]], on="sensor_id", how="inner", validate="many_to_one")
    if aligned.duplicated(["time","role"]).any(): raise ValueError("D4同刻候选点重复，未任选或平均")
    matrix = aligned.pivot(index="time", columns="role", values="value")
    a_names = [n for n in points.role if n.startswith("A")]
    b_names = [n for n in points.role if n.startswith("B")]
    if len(points)!=9 or len(a_names)!=1 or len(b_names)!=8: raise ValueError("D4候选点不完整")
    expected = pd.date_range(window["start"],window["end"],freq="h",inclusive="left").tz_convert("Asia/Shanghai").tz_localize(None)
    matrix = matrix.reindex(index=expected, columns=a_names+b_names)
    a,b = matrix[a_names[0]], matrix[b_names]
    valid=a.gt(0)&a.le(1200)&b.gt(0).all(axis=1)&b.le(1200).all(axis=1)&a.notna()&b.notna().all(axis=1)
    frame=pd.DataFrame({"time":matrix.index,"D4_trial":(b.mean(axis=1)/a).where(valid).values,
                        "input_valid":valid.values,"mapping_confirmed":False})
    frame["invalid_roles"] = matrix.apply(lambda row: ",".join(str(k) for k,v in row.items() if pd.isna(v) or not 0<v<=1200), axis=1).values
    return frame_result(frame,"M07a/b: circulation_d4_candidates + temperature_long",window,limit=len(frame),
                        metric=metric,unit="无量纲",valid_hours=int(valid.sum()),candidate_points=json.loads(points.to_json(orient="records",force_ascii=False)),
                        note="7.790m候选组试算；沿用原示例0<T≤1200输入判据，B2异常处理未确认；不据此认定环流强弱。")
