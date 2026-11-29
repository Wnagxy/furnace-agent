"""Small navigation context for an already-built, read-only Wiki."""
import re
from pathlib import Path


def navigation_index(root: Path) -> str:
    """Keep every indexed page and a short hint; full pages remain searchable."""
    text = (root / "index.md").read_text(encoding="utf-8-sig")
    lines = []
    for line in text.splitlines():
        if line.startswith("#"):
            lines.append(line)
            continue
        match = re.match(r"\s*-\s*\[\[([^\]]+)\]\](.*)", line)
        if match:
            hint = match[2].strip().removeprefix("—").strip()
            lines.append(f"- [[{match[1]}]] — {hint[:100]}" + ("…" if len(hint) > 100 else ""))
    # Small/custom indexes need not use wikilinks.
    if not any("[[" in line for line in lines):
        return text
    return "\n".join(lines)


def query_skill(path: Path) -> str:
    text = path.read_text(encoding="utf-8-sig")
    match = re.search(r"^### 2\. Query\s*\n(.*?)(?=^### |\Z)", text, re.M | re.S)
    # If an upstream skill changes structure, retain its instructions instead of
    # silently substituting a different skill or omitting its query rules.
    return match[0].strip() if match else text
