"""Build a source-grounded, cold-start HWP graph without rewriting papers."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import zipfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
DATASET = "zhongye-hearth-hwp-v1"
TERMS = {
    "circulation": ["环流", "冶炼强度", "死料柱", r"\bcirculation\b", r"\bdeadman\b", r"\bdead man\b", r"hot metal flow"],
    "harmful_elements": ["有害元素", "碱金属", "锌", "铅", r"\balkali\b", r"\bzinc\b", r"\blead\b", r"\bZn\b", r"\bPb\b"],
    "air_gap": ["气隙", "接触热阻", "界面热阻", r"air[ -]gap", r"contact thermal resistance"],
    "grouting": ["灌浆", "压浆", "注浆", r"\bgrouting\b", r"\bgrout\b"],
    "cooling_damage": ["漏水", "破损", "冷却壁损坏", "风口损坏", r"water leakage", r"water leak", r"stave damage", r"tuyere damage"],
}
EXCLUDED = {
    "Blast furnace campaign extension by fundamental understanding of hearth processes.md",
    "Influence of TiO2 on the Viscosity of a High Alumina Slag and on Carbon Brick Corrosion.md",
}


def digest(value):
    return hashlib.sha256(value if isinstance(value, bytes) else value.encode("utf-8")).hexdigest()


def identity(kind, *parts):
    return "zhongye_" + kind + "_" + digest(json.dumps(parts, ensure_ascii=False))[:24]


def workbook_headers(path):
    """Read only the cause headings; document content is never executed."""
    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(path) as z:
        shared = []
        if "xl/sharedStrings.xml" in z.namelist():
            for item in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", ns):
                shared.append("".join(n.text or "" for n in item.iterfind(".//m:t", ns)))
        sheets = ET.fromstring(z.read("xl/workbook.xml"))
        sheet = next(s for s in sheets.findall("m:sheets/m:sheet", ns) if s.get("name") == "Sheet3")
        relation = sheet.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")
        rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        target = next(r.get("Target") for r in rels if r.get("Id") == relation)
        target = target.lstrip("/") if target.startswith("/") else "xl/" + target
        result = {}
        for cell in ET.fromstring(z.read(target)).findall(".//m:sheetData/m:row/m:c", ns):
            if cell.get("r") not in [f"{c}3" for c in "BCDEF"]:
                continue
            value = cell.findtext("m:v", "", ns)
            result[cell.get("r")] = (shared[int(value)] if cell.get("t") == "s" else
                "".join(n.text or "" for n in cell.iterfind(".//m:t", ns)) if cell.get("t") == "inlineStr" else value)
        return result


def sections(lines):
    start, title, fence = 0, "Document opening", None
    for i, line in enumerate(lines):
        marker = re.match(r"^\s*(`{3,}|~{3,})", line)
        if marker:
            if fence is None:
                fence = marker[1][0]
            elif marker[1][0] == fence:
                fence = None
        heading = re.match(r"^#{1,6}\s+(.+?)\s*#*\s*$", line) if fence is None else None
        if heading:
            if any(s.strip() for s in lines[start:i]):
                yield start, i, title
            start, title = i, heading[1]
    if any(s.strip() for s in lines[start:]):
        yield start, len(lines), title


def blocks(lines, start, end):
    first, fence, math, table = start, None, False, 0
    for i in range(start, end):
        line = lines[i]
        marker = re.match(r"^\s*(`{3,}|~{3,})", line)
        if marker:
            fence = None if fence == marker[1][0] else marker[1][0] if fence is None else fence
        if fence is None:
            if line.count("$$") % 2:
                math = not math
            table += len(re.findall(r"<table\b", line, re.I)) - len(re.findall(r"</table\s*>", line, re.I))
        if not line.strip() and fence is None and not math and table <= 0:
            if any(s.strip() for s in lines[first:i]):
                yield first, i
            first = i + 1
    if any(s.strip() for s in lines[first:end]):
        yield first, end


def chunk_ranges(lines, start, end, target=2400):
    current = None
    for lo, hi in blocks(lines, start, end):
        if current and len("\n".join(lines[current[0]:hi])) > target:
            yield current
            current = None
        current = (current[0], hi) if current else (lo, hi)
    if current:
        yield current


def associations(text):
    return {cause: [term for term in terms if re.search(term, text, re.I)]
            for cause, terms in TERMS.items() if any(re.search(term, text, re.I) for term in terms)}


def build_graph(wiki, matrix, workbook=None):
    branches = json.loads(matrix.read_text(encoding="utf-8-sig"))["branches"]
    if {b["id"] for b in branches} != set(TERMS):
        raise ValueError("Expected exactly the five workbook causes")
    headers = workbook_headers(workbook) if workbook else None
    nodes, edges, documents = [], [], []
    def node(label, uuid, **props):
        nodes.append({"label": label, "uuid": uuid, "dataset": DATASET, **props})
    def edge(source, target, relation, **props):
        edges.append({"source": source, "target": target, "relation": relation, **props})
    for branch, column in zip(branches, "BCDEF"):
        if headers and headers[column + "3"] != branch["label"]:
            raise ValueError("Workbook headings differ from the recorded matrix")
        node("Abstract", "zhongye_abs_" + branch["id"], name=branch["label"],
             cause_id=branch["id"], source_cell="Sheet3!" + column + "3", mapping_state="user_confirmed")
    for path in sorted((wiki / "raw/text").glob("*.md")):
        if path.name.startswith(".") or path.name in EXCLUDED:
            continue
        if not path.resolve().is_relative_to(wiki.resolve()):
            raise ValueError("Source outside knowledge root")
        raw = path.read_bytes()
        version = digest(raw)
        lines = raw.decode("utf-8-sig").splitlines()
        relative = path.relative_to(wiki).as_posix()
        doc_id = identity("doc", relative, version)
        node("Document", doc_id, title=path.stem, source_path=relative, source_version=version, total_lines=len(lines))
        documents.append({"path": relative, "sha256": version})
        for lo, hi, heading in sections(lines):
            section_id = identity("section", doc_id, lo + 1, hi)
            members, topics = [], set()
            for chunk_index, (start, end) in enumerate(chunk_ranges(lines, lo, hi)):
                text = "\n".join(lines[start:end])
                found = associations(heading + "\n" + text)
                topics.update(found)
                chunk_id = identity("fact", doc_id, start + 1, end, digest(text))
                node("Fact", chunk_id, title=heading, document_id=doc_id, source_path=relative,
                     source_version=version, start_line=start + 1, end_line=end, text_content=text,
                     content_sha256=digest(text), topic_ids=sorted(found),
                     association_terms=json.dumps(found, ensure_ascii=False), mapping_state="candidate_unreviewed",
                     statement_status="not_assessed", oversized=len(text) > 2400,
                     chunk_index=chunk_index, sent_index=chunk_index)
                members.append(chunk_id)
            node("SubAbstract", section_id, title=heading, document_id=doc_id, source_path=relative,
                 source_version=version, start_line=lo + 1, end_line=hi,
                 topic_ids=sorted(topics), mapping_state="candidate_unreviewed")
            edge(doc_id, section_id, "HAS_SECTION")
            for chunk_id in members:
                edge(section_id, chunk_id, "PARENT_OF", dynamic_weight=0.2, weight_state="cold_start")
            for topic in sorted(topics):
                edge("zhongye_abs_" + topic, section_id, "PARENT_OF", dynamic_weight=0.2,
                     weight_state="cold_start", mapping_method="lexical_candidate_v1", mapping_state="candidate_unreviewed")
    fingerprint = digest(json.dumps({"documents": documents, "terms": TERMS, "format": 1}, sort_keys=True, ensure_ascii=False))
    for n in nodes:
        n["corpus_version"] = fingerprint
    return {"format_version": 1, "dataset": DATASET, "corpus_version": fingerprint,
            "source_workbook_sha256": digest(workbook.read_bytes()) if workbook else None,
            "documents": documents, "nodes": nodes, "edges": edges}


def validate_graph(graph, wiki):
    ids = {n["uuid"] for n in graph["nodes"]}
    if len(ids) != len(graph["nodes"]):
        raise ValueError("Duplicate node IDs")
    if any(e["source"] not in ids or e["target"] not in ids for e in graph["edges"]):
        raise ValueError("Dangling edge")
    sources = {}
    for n in graph["nodes"]:
        if n["label"] != "Fact":
            continue
        if n["source_path"] not in sources:
            raw = (wiki / n["source_path"]).read_bytes()
            sources[n["source_path"]] = (digest(raw), raw.decode("utf-8-sig").splitlines())
        version, lines = sources[n["source_path"]]
        text = "\n".join(lines[n["start_line"] - 1:n["end_line"]])
        if version != n["source_version"] or text != n["text_content"] or digest(text) != n["content_sha256"]:
            raise ValueError("Original source verification failed: " + n["uuid"])


def import_graph(graph, uri, user, password, database):
    from neo4j import GraphDatabase
    # Explicit target only; no database creation, deletion or existing-graph reset.
    with GraphDatabase.driver(uri, auth=(user, password), connection_timeout=8) as driver:
        driver.verify_connectivity()
        with driver.session(database=database) as s:
            s.run("RETURN 1 AS connected").consume()
            s.run("CREATE CONSTRAINT zhongye_hwp_uuid IF NOT EXISTS FOR (n:HearthHWP) REQUIRE n.uuid IS UNIQUE").consume()
            for label in ("Abstract", "Document", "SubAbstract", "Fact"):
                rows = [{k: v for k, v in n.items() if k != "label"} for n in graph["nodes"] if n["label"] == label]
                for i in range(0, len(rows), 200):
                    s.run(f"UNWIND $rows AS row MERGE (n:HearthHWP:{label} {{uuid:row.uuid}}) SET n += row",
                          rows=rows[i:i + 200]).consume()
            for relation in ("HAS_SECTION", "PARENT_OF"):
                rows = [e for e in graph["edges"] if e["relation"] == relation]
                for i in range(0, len(rows), 300):
                    s.run(f"UNWIND $rows AS row MATCH (a:HearthHWP {{uuid:row.source}}), (b:HearthHWP {{uuid:row.target}}) "
                          f"MERGE (a)-[r:{relation}]->(b) ON CREATE SET r += row "
                          "SET r.corpus_version=$version,r.dataset=$dataset",
                          rows=rows[i:i + 300], version=graph["corpus_version"], dataset=DATASET).consume()
            counts = s.run("MATCH (n:HearthHWP {dataset:$dataset,corpus_version:$version}) RETURN labels(n) AS labels,count(*) AS count",
                           dataset=DATASET, version=graph["corpus_version"]).data()
            total = sum(row["count"] for row in counts)
            if total != len(graph["nodes"]):
                raise ValueError("Imported node count does not match build")
            return counts


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--wiki", type=Path, default=ROOT / "knowledge/wiki")
    p.add_argument("--workbook", type=Path)
    p.add_argument("--output", type=Path, default=ROOT / "var/hwp-graph/graph.json")
    p.add_argument("--import-neo4j", action="store_true")
    p.add_argument("--database", default="zhongye")
    args = p.parse_args()
    graph = build_graph(args.wiki, ROOT / "config/hearth_matrix.json", args.workbook)
    validate_graph(graph, args.wiki)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(graph, ensure_ascii=False), encoding="utf-8")
    from collections import Counter
    summary = {"documents": len(graph["documents"]), "nodes": dict(Counter(n["label"] for n in graph["nodes"])),
               "edges": len(graph["edges"]), "unclassified_chunks": sum(n["label"] == "Fact" and not n["topic_ids"] for n in graph["nodes"]),
               "corpus_version": graph["corpus_version"], "mapping_state": "lexical_candidates_not_expert_reviewed",
               "weights": "uniform_0.2_no_training", "output": str(args.output)}
    if args.import_neo4j:
        secret = os.environ.get("HWP_RAG_NEO4J_PASSWORD", "")
        if not secret:
            raise ValueError("HWP_RAG_NEO4J_PASSWORD is not configured; graph export was built")
        summary["neo4j"] = import_graph(graph, os.getenv("HWP_RAG_NEO4J_URI", "bolt://localhost:7687"),
                                       os.getenv("HWP_RAG_NEO4J_USER", "neo4j"), secret, args.database)
    args.output.with_name("summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
