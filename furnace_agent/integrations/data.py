import httpx

from ..models import SensorDataset, SupportingDataset


class HttpSensorSource:
    """Configured POST /query read-only contract; actual plant mapping stays outside models."""
    def __init__(self, url, key="", timeout=20, transport=None):
        self.url, self.key, self.timeout, self.transport = url.rstrip("/"), key, timeout, transport

    async def query(self, furnace_id, time_range, point_ids, principal):
        principal.require_furnace(furnace_id)
        async with httpx.AsyncClient(transport=self.transport, timeout=self.timeout) as c:
            r = await c.post(self.url + "/query", headers={"Authorization": "Bearer " + self.key} if self.key else {},
                             json={"furnace_id": furnace_id, "time_range": time_range.model_dump(mode="json"), "point_ids": point_ids})
            r.raise_for_status()
            ds = SensorDataset.model_validate(r.json())
        if ds.furnace_id != furnace_id or ds.time_range != time_range:
            raise ValueError("sensor source returned mismatched furnace/window")
        if point_ids and {p.point_id for p in ds.points} - set(point_ids):
            raise ValueError("sensor source returned unrequested points")
        return ds.model_copy(update={"source_type": "http"})


def supporting_slice(dataset: SupportingDataset, furnace_id, time_range, kind=None):
    return dataset.model_copy(update={"records": [r for r in dataset.records
        if r.furnace_id == furnace_id and (kind is None or r.kind == kind)
        and r.time_range.start <= time_range.end and r.time_range.end >= time_range.start]})
