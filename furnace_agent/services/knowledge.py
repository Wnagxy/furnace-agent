"""Read-only knowledge adapters. A task pins the first observed document version."""
import hashlib

import httpx

from ..models import KnowledgeEvidence


class KnowledgeError(RuntimeError):
    pass




class HttpKnowledge:
    """Contract adapter: POST /search; POST /read. No arbitrary URL arguments."""
    def __init__(self, url, key, timeout=20, transport=None):
        self.url, self.key, self.timeout, self.transport = url.rstrip("/"), key, timeout, transport

    async def request(self, path, payload):
        try:
            async with httpx.AsyncClient(transport=self.transport, timeout=self.timeout) as c:
                response = await c.post(self.url + path, json=payload,
                                        headers={"Authorization": "Bearer " + self.key} if self.key else {})
                response.raise_for_status()
                return response.json()
        except (httpx.HTTPError, ValueError) as e:
            raise KnowledgeError("knowledge service unavailable: " + type(e).__name__) from e

    async def search(self, query, principal, top_k=5):
        result = await self.request("/search", {"query": query, "top_k": top_k,
                                    "scopes": sorted(principal.knowledge_scopes)})
        # Recheck scope even when the remote service filters its results.
        docs = [KnowledgeEvidence.model_validate(x) for x in result["items"]]
        return [d for d in docs if d.scope in principal.knowledge_scopes][:top_k]

    async def read(self, document_id, version, locator, principal):
        raw = await self.request("/read", {"document_id": document_id, "version": version,
                               "locator": locator, "scopes": sorted(principal.knowledge_scopes)})
        doc = KnowledgeEvidence.model_validate(raw)
        if (doc.scope not in principal.knowledge_scopes or doc.document_id != document_id
                or doc.version != version or doc.locator != locator):
            raise KnowledgeError("knowledge service returned mismatched source")
        return doc.model_copy(update={"verified_full_text": True})


class UnconfiguredKnowledge:
    async def search(self, *args, **kwargs):
        raise KnowledgeError("knowledge source is not configured")

    async def read(self, *args, **kwargs):
        raise KnowledgeError("knowledge source is not configured")


class WikiKnowledge:
    """Expose existing WikiRun source snapshots through the existing knowledge tools."""
    def __init__(self, root):
        from .wiki import WikiRun
        self.run = WikiRun(root)

    async def search(self, query, principal, top_k=5):
        if 'wiki' not in principal.knowledge_scopes: return []
        import re
        words=set(re.findall(r'[\u4e00-\u9fff]{2,}|[A-Za-z]{3,}',query))
        ranked=[]
        for path,(version,lines) in self.run.snapshots.items():
            scores=[sum(word in line for word in words) for line in lines]
            if not scores or not max(scores): continue
            center=max(range(len(scores)),key=scores.__getitem__)
            start=max(0,center-2);end=min(len(lines),center+3)
            text='\n'.join(lines[start:end])
            if len(text)>12000: continue
            ranked.append((max(scores),path,version,start,end,text))
        ranked.sort(key=lambda row:(-row[0],str(row[1])))
        return [KnowledgeEvidence(document_id=path.relative_to(self.run.root).as_posix(),title=path.stem,
                version=version,locator=f'lines:{start+1}-{end}',content=text,source_ref=str(path),scope='wiki',
                applicability=[],rule_state='reference') for _,path,version,start,end,text in ranked[:top_k]]

    async def read(self, document_id, version, locator, principal):
        import re
        if 'wiki' not in principal.knowledge_scopes: raise PermissionError('wiki scope required')
        path=self.run.path(document_id); snapshot=self.run.snapshots.get(path)
        if not snapshot or snapshot[0]!=version: raise KnowledgeError('source/version not in pinned Wiki snapshot')
        match=re.fullmatch(r'lines:(\d+)-(\d+)',locator)
        if not match: raise KnowledgeError('invalid source locator')
        start,end=map(int,match.groups());lines=snapshot[1]
        if not 1<=start<=end<=len(lines): raise KnowledgeError('source range outside document')
        return KnowledgeEvidence(document_id=document_id,title=path.stem,version=version,locator=locator,
            content='\n'.join(lines[start-1:end]),source_ref=str(path),scope='wiki',verified_full_text=True,
            applicability=[],rule_state='reference')


class TaskKnowledge:
    def __init__(self, store, adapter):
        self.store, self.adapter = store, adapter

    async def search(self, task_id, query, principal, top_k=5):
        snapshots = {(e["document_id"], e["locator"]): e for e in self.store.evidence(task_id) if e["kind"] == "knowledge"}
        versions = {e["document_id"]: e["version"] for e in snapshots.values()}
        docs = await self.adapter.search(query, principal, top_k)
        results = []
        for doc in docs:
            pinned = snapshots.get((doc.document_id, doc.locator))
            if doc.document_id in versions and versions[doc.document_id] != doc.version:
                raise KnowledgeError("document changed during task; pinned version unavailable in search")
            # IDs are allocated by the task service, never trusted from a remote backend.
            if pinned:
                doc = KnowledgeEvidence.model_validate({k: v for k, v in pinned.items() if k != "kind"})
            else:
                digest = hashlib.sha256((task_id + doc.document_id + doc.version + doc.locator).encode()).hexdigest()[:24]
                doc = doc.model_copy(update={"evidence_id": "knowledge_" + digest, "verified_full_text": False})
            self.store.add_evidence(task_id, "knowledge", doc)
            results.append(doc)
        return results

    async def read(self, task_id, evidence_id, principal, locator=None):
        pinned = next((x for x in self.store.evidence(task_id)
                       if x["kind"] == "knowledge" and x["evidence_id"] == evidence_id), None)
        if not pinned or pinned["scope"] not in principal.knowledge_scopes:
            raise PermissionError("evidence not in this task scope")
        if pinned["verified_full_text"] and (locator is None or locator == pinned["locator"]):
            return KnowledgeEvidence.model_validate({k: v for k, v in pinned.items() if k != "kind"})
        target = locator or pinned["locator"]
        doc = await self.adapter.read(pinned["document_id"], pinned["version"], target, principal)
        if target == pinned["locator"] and pinned["content"] not in doc.content:
            raise KnowledgeError("source content changed without a version change")
        if target != pinned["locator"]:
            evidence_id = "knowledge_" + hashlib.sha256((task_id + doc.document_id + doc.version + doc.locator).encode()).hexdigest()[:24]
        doc = doc.model_copy(update={"evidence_id": evidence_id})
        self.store.add_evidence(task_id, "knowledge", doc)
        return doc

